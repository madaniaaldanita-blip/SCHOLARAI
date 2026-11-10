from routers.auth import router as auth_router
from routers.simulasi import router as simulasi_router
from routers.mahasiswa import router as mahasiswa_router
from routers.admin import router as admin_router

__all__ = ["auth_router", "simulasi_router", "mahasiswa_router", "admin_router"]

