from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import RedirectResponse

from app.api.endpoints import auth, smart_cart, users, products, orders
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description=settings.PROJECT_DESCRIPTION,
)

# CORS Middleware (remains the same)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# API Routers (remains the same)
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(smart_cart.router, prefix="/api/v1/smart-cart", tags=["Smart Cart"])
app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["Orders"])


# --- CORRECTED LOGIC ---

# 1. Redirect the root URL "/" to your login page.
# This must come BEFORE the app.mount line.
@app.get("/")
def read_root():
    return RedirectResponse(url="/login.html")


# 2. Mount the entire 'frontend' directory. This one line handles serving
#    login.html, index.html, and all your CSS/JS files.
# This must be the LAST routing command in your file.
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")