from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.orchestrator import run_travel_agent
from app.schemas.request import TravelRequest

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "request": request,
            "defaults": {
                "origin": "LON",
                "max_budget_eur": 250,
                "min_days": 2,
                "max_days": 4,
                "allow_monday_leave": True,
                "red_eye_tolerance": "low",
                "pace_preference": "medium",
            },
            "result": None,
        },
    )


@router.post("/plan", response_class=HTMLResponse)
def plan_trip(
    request: Request,
    origin: str = Form(...),
    max_budget_eur: int = Form(...),
    min_days: int = Form(...),
    max_days: int = Form(...),
    allow_monday_leave: str = Form("true"),
    red_eye_tolerance: str = Form(...),
    pace_preference: str = Form(...),
):
    travel_request = TravelRequest(
        origin=origin,
        max_budget_eur=max_budget_eur,
        min_days=min_days,
        max_days=max_days,
        allow_monday_leave=allow_monday_leave == "true",
        red_eye_tolerance=red_eye_tolerance,
        pace_preference=pace_preference,
    )
    result = run_travel_agent(travel_request)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "request": request,
            "defaults": travel_request.model_dump(),
            "result": result,
        },
    )
