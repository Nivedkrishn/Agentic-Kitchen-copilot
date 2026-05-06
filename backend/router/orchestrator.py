from typing import Dict, Any, Callable
from langgraph.graph import StateGraph
from models.state import AgentState
from agents.base_agent import BaseAgent


class WorkflowOrchestrator:
    """Smart Kitchen Orchestrator (Stable Final Version)"""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.graph = StateGraph(AgentState)
        self._is_compiled = False

    # --------------------------------------------------
    # Agent Registration
    # --------------------------------------------------

    def register_agent(self, agent: BaseAgent) -> None:
        self.agents[agent.name] = agent

    # --------------------------------------------------
    # Agent Wrapper
    # --------------------------------------------------

    def _create_agent_function(
        self, agent: BaseAgent
    ) -> Callable[[AgentState], Dict[str, Any]]:

        async def agent_function(state: AgentState) -> Dict[str, Any]:

            if not agent.validate_inputs(state):
                return {"error": f"Missing required inputs for {agent.name}"}

            try:
                updates: Dict[str, Any] = {}
                updates["current_agent"] = agent.name

                agent_updates = await agent.process(state)
                updates.update(agent_updates)

                completed = list(state.get("completed_agents", []))
                if agent.name not in completed:
                    completed.append(agent.name)

                updates["completed_agents"] = completed

                return updates

            except Exception as e:
                return {"error": f"Error in {agent.name}: {str(e)}"}

        return agent_function

    # --------------------------------------------------
    # SMART ROUTER
    # --------------------------------------------------

    async def _router_function(self, state: AgentState) -> Dict[str, Any]:

        # If error → go to response generator
        if state.get("error"):
            return {"next": "response_generator_agent"}

        current = state.get("current_agent")

        # After Recipe Agent
        if current == "recipe_agent":

            strict_mode = state.get("strict_inventory", False)
            recipe_data = state.get("recipe_data", {})
            completed = state.get("completed_agents", [])

            missing = recipe_data.get("missing_ingredients", []) if isinstance(recipe_data, dict) else getattr(recipe_data, "missing_ingredients", [])
            substitutions = recipe_data.get("substitutions", []) if isinstance(recipe_data, dict) else getattr(recipe_data, "substitutions", [])

            if strict_mode:
                return {"next": "response_generator_agent"}

            if substitutions:
                return {"next": "response_generator_agent"}

            if missing and "shopping_agent" not in completed:
                return {"next": "shopping_agent"}

            # Always compute nutrition for every recipe
            if recipe_data and "health_agent" not in completed:
                return {"next": "health_agent"}

            return {"next": "response_generator_agent"}

        # After Shopping Agent
        if current == "shopping_agent":
            completed = state.get("completed_agents", [])
            recipe_data = state.get("recipe_data", {})
            # Run health_agent after shopping too
            if recipe_data and "health_agent" not in completed:
                return {"next": "health_agent"}
            return {"next": "response_generator_agent"}

        # After Health Agent
        if current == "health_agent":
            return {"next": "response_generator_agent"}

        # Default Required Agent Flow
        required = state.get("required_agents", [])
        completed = state.get("completed_agents", [])

        for agent_name in required:
            if agent_name not in completed:
                return {"next": agent_name}

        return {"next": "response_generator_agent"}

    # --------------------------------------------------
    # Build Workflow
    # --------------------------------------------------

    def build_workflow(self) -> None:

        if self._is_compiled:
            return

        # 1️⃣ Add router
        self.graph.add_node("router", self._router_function)

        # 2️⃣ Add ALL registered agents (including response_generator_agent)
        for agent_name, agent in self.agents.items():
            self.graph.add_node(
                agent_name,
                self._create_agent_function(agent),
            )

        # 3️⃣ Entry point
        self.graph.set_entry_point("router")

        # 4️⃣ Routing map
        routing_map = {name: name for name in self.agents}

        self.graph.add_conditional_edges(
            "router",
            lambda state: state["next"],
            routing_map,
        )

        # 5️⃣ Agents loop back to router
        for agent_name in self.agents:
            if agent_name != "response_generator_agent":
                self.graph.add_edge(agent_name, "router")

        self._is_compiled = True

    # --------------------------------------------------
    # Execute
    # --------------------------------------------------

    def compile(self):
        if not self._is_compiled:
            self.build_workflow()
        return self.graph.compile()

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        app = self.compile()
        return await app.ainvoke(state)
