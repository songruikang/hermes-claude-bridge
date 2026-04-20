from app.personalization.profile_resolver import build_planning_context, build_profile_from_request, resolve_request_from_context
from app.schemas.intent import TripPlanningIntent
from app.schemas.planning_context import TravelPlanningContext
from app.schemas.request import TravelRequest
from app.schemas.result_bundle import ResultBundle
from app.skills.itinerary_planner import build_itinerary
from app.skills.return_tradeoff_analyzer import analyze_return_tradeoffs
from app.skills.trip_candidate_ranker import rank_trip_candidates
from app.skills.weekend_flight_scout import scout_weekend_flights


def _build_result_bundle(request: TravelRequest, context: TravelPlanningContext | None = None) -> ResultBundle:
    flights = scout_weekend_flights(request)
    ranked = rank_trip_candidates(
        flights,
        request,
        profile=context.user_profile if context else None,
    )
    top_candidates = ranked[:3]
    selected = top_candidates[0]
    tradeoff = analyze_return_tradeoffs(selected.destination, flights, request)
    itinerary = build_itinerary(selected.destination, request)

    summary = (
        f"本周末最推荐 {selected.destination}：预算内、短途友好、"
        f"周末可玩性高，综合得分 {selected.score}。"
    )

    assumptions = [
        "航班价格与时刻为 mock 数据",
        "城市内景点与动线为静态模板",
        "返程体力成本基于规则估算，不代表真实个人状态",
    ]

    return ResultBundle(
        summary=summary,
        top_candidates=top_candidates,
        selected_tradeoff=tradeoff,
        selected_itinerary=itinerary,
        assumptions=assumptions,
        resolved_request=request,
        user_profile_snapshot=context.user_profile if context else None,
        runtime_context=context.runtime_context if context else None,
    )


def run_travel_agent(request: TravelRequest) -> ResultBundle:
    profile = build_profile_from_request(request)
    context = build_planning_context(
        intent=TripPlanningIntent(),
        user_profile=profile,
        source="web_ui",
    )
    return _build_result_bundle(request, context)



def run_travel_agent_for_context(context: TravelPlanningContext) -> ResultBundle:
    request = resolve_request_from_context(context)
    return _build_result_bundle(request, context)
