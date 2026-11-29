from fastapi import Request;
import time;
from starlette.middleware.base import BaseHTTPMiddleware;

# an example of class based middlewares, for this we need to extend the base class
# we can also use function based middlewares for that we need to use the @app.middleware('http') decorector on a function
# for class based middlewares we must register the class like app.add_middleware('RequestTimeMiddleware')
# function based middleware is executed on the app or router using the decorator
class RequestTimeMiddleware(BaseHTTPMiddleware):
    # overwrite the super class's dispatch method
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter();
        response = await call_next(request); # may call other middlewares, dependencies, functions etc. the request goes through the middleware chain
        response.headers['X-Process-Time'] = str(time.perf_counter() - start_time);
        return response; # return to a parent middleware which invoked this middleware and eventually the response is returned to the client
