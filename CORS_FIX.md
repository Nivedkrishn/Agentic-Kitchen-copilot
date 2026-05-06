# CORS Error Fix Guide

## Problem
CORS errors occur when the frontend (running on `http://localhost:3002`) tries to access the backend API (`http://localhost:8004`).

## Solution

### Step 1: Verify Backend CORS Configuration

The backend CORS is now configured to allow:
- `http://localhost:3000`
- `http://localhost:3001`
- `http://localhost:3002` ✅
- `http://localhost:5173`
- `http://127.0.0.1:3000`
- `http://127.0.0.1:3001`
- `http://127.0.0.1:3002` ✅
- `http://127.0.0.1:5173`

### Step 2: Restart Backend Server

**IMPORTANT**: After updating CORS configuration, you MUST restart the backend server for changes to take effect.

```bash
# Stop the current backend server (Ctrl+C)
# Then restart it:
cd backend
python app.py
```

### Step 3: Verify Backend is Running

Check that the backend is accessible:
```bash
# In a new terminal or browser
curl http://localhost:8004/health
```

You should see:
```json
{"status": "healthy", "backend": "running"}
```

### Step 4: Check Frontend Port

Make sure your frontend is running on one of the allowed ports:
- Port 3000, 3001, 3002, or 5173

If using a different port, update `backend/app.py` CORS configuration.

### Step 5: Test CORS Headers

After restarting backend, check CORS headers:
```bash
curl -H "Origin: http://localhost:3002" \
     -H "Access-Control-Request-Method: POST" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS \
     http://localhost:8004/health \
     -v
```

You should see headers like:
```
Access-Control-Allow-Origin: http://localhost:3002
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS, PATCH
Access-Control-Allow-Headers: *
```

## Common Issues

### Issue 1: Backend Not Running
**Symptom**: `ERR_FAILED` or connection refused
**Solution**: Start the backend server with `python backend/app.py`

### Issue 2: Backend Not Restarted After CORS Change
**Symptom**: CORS errors persist even after updating config
**Solution**: Restart the backend server

### Issue 3: Wrong Port in CORS Config
**Symptom**: Frontend on different port than configured
**Solution**: Add your frontend port to `allow_origins` in `backend/app.py`

### Issue 4: Browser Cache
**Symptom**: Old CORS errors cached
**Solution**: Hard refresh browser (Ctrl+Shift+R or Cmd+Shift+R)

## Quick Fix Checklist

- [ ] Backend CORS includes port 3002
- [ ] Backend server is running on port 8004
- [ ] Backend server was restarted after CORS changes
- [ ] Frontend is running on allowed port (3000, 3001, 3002, or 5173)
- [ ] Browser cache cleared (hard refresh)
- [ ] Check browser console for specific error messages

## Testing

1. Open browser DevTools (F12)
2. Go to Network tab
3. Try making a request from frontend
4. Check the request headers and response headers
5. Look for `Access-Control-Allow-Origin` header in response

If you see `Access-Control-Allow-Origin: http://localhost:3002` in the response, CORS is working correctly!
