from fastapi import APIRouter

from domain import equipment_routes, setup_routes

router = APIRouter()
router.include_router(equipment_routes.router)
router.include_router(setup_routes.router)
