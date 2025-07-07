import time

def timer(function):
    """logging function, 
    outputs the time a function needed to be run; 
    should be used as decorator 
    ("@timer" on line before function declaration)
    """
    def wrapper(*args, **kwargs):
        start = time.time()
        result = function(*args, **kwargs)
        print(f"{function.__name__} took: ",time.time()-start," seconds.")
        return result
    
    return wrapper

def log_func(func):
    def wrapper(*args, **kwargs):
        print(f"{func.__name__}()")
        return func(*args, **kwargs)

    return wrapper

def time_logger(func):
    def wrapper(*args, **kwargs):
        print(f"{func.__name__}()")
        start = time.time()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took: ",time.time()-start," seconds.")
        return result
    return wrapper