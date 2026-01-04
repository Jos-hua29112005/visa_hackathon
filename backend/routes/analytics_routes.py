"""
Analytics Routes - Dashboard metrics and data analysis endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.analytics_service import AnalyticsService
from services.forecast_service import ForecastService

router = APIRouter()

# Initialize services
analytics_service = AnalyticsService()
forecast_service = ForecastService()

@router.get("/overview")
async def get_overview():
    """Get comprehensive dashboard metrics"""
    try:
        metrics = analytics_service.get_overview_metrics()
        return {
            "success": True,
            "data": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trends")
async def get_trends(
    report_type: str = Query(..., description="Report type: authorization, settlement, clearing"),
    metric: str = Query("count", description="Metric: count, amount, approval_rate"),
    group_by: str = Query("date", description="Group by: date, merchant, scheme")
):
    """Get time-series trend data for charts"""
    try:
        data = analytics_service.get_trend_data(report_type, metric, group_by)
        if "error" in data:
            raise HTTPException(status_code=400, detail=data["error"])
        return {
            "success": True,
            "data": data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/scheme-comparison")
async def get_scheme_comparison():
    """Compare Visa vs Mastercard metrics"""
    try:
        comparison = analytics_service.get_scheme_comparison()
        return {
            "success": True,
            "data": comparison
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/merchants")
async def get_merchant_analysis():
    """Get merchant-level analysis"""
    try:
        analysis = analytics_service.get_merchant_analysis()
        if "error" in analysis:
            raise HTTPException(status_code=400, detail=analysis["error"])
        return {
            "success": True,
            "data": analysis
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/declines")
async def get_decline_analysis():
    """Analyze transaction declines"""
    try:
        analysis = analytics_service.get_decline_analysis()
        if "error" in analysis:
            raise HTTPException(status_code=400, detail=analysis["error"])
        return {
            "success": True,
            "data": analysis
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/forecast/volume")
async def forecast_volume(periods: int = Query(7, ge=1, le=30)):
    """Get transaction volume forecast"""
    try:
        forecast = forecast_service.forecast_transaction_volume(periods)
        if "error" in forecast:
            raise HTTPException(status_code=400, detail=forecast["error"])
        return {
            "success": True,
            "data": forecast
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/forecast/settlement")
async def forecast_settlement(periods: int = Query(7, ge=1, le=30)):
    """Get settlement amount forecast"""
    try:
        forecast = forecast_service.forecast_settlement_amounts(periods)
        if "error" in forecast:
            raise HTTPException(status_code=400, detail=forecast["error"])
        return {
            "success": True,
            "data": forecast
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/forecast/fees")
async def forecast_fees(periods: int = Query(7, ge=1, le=30)):
    """Get fee forecast"""
    try:
        forecast = forecast_service.forecast_fees(periods)
        if "error" in forecast:
            raise HTTPException(status_code=400, detail=forecast["error"])
        return {
            "success": True,
            "data": forecast
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/anomalies")
async def get_anomalies(
    report_type: str = Query("authorization", description="Report type to analyze")
):
    """Detect anomalies in transaction patterns"""
    try:
        anomalies = forecast_service.detect_anomalies(report_type)
        if "error" in anomalies:
            raise HTTPException(status_code=400, detail=anomalies["error"])
        return {
            "success": True,
            "data": anomalies
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cross-analysis")
async def get_cross_analysis():
    """Get cross-report analysis (authorization vs settlement)"""
    try:
        overview = analytics_service.get_overview_metrics()
        scheme_comparison = analytics_service.get_scheme_comparison()
        
        return {
            "success": True,
            "data": {
                "authorization_vs_settlement": overview.get("cross_analysis", {}),
                "by_scheme": scheme_comparison,
                "summary": {
                    "total_authorized": overview.get("authorization", {}).get("total_approved_amount", 0),
                    "total_settled": overview.get("settlement", {}).get("total_gross", 0),
                    "total_fees": (
                        overview.get("settlement", {}).get("total_interchange_fees", 0) +
                        overview.get("settlement", {}).get("total_scheme_fees", 0)
                    )
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
