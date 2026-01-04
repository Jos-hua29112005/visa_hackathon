"""
Analytics Service - Data analysis and cross-report correlation for payment reports
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import os
from datetime import datetime, timedelta

class AnalyticsService:
    def __init__(self, data_directory: str = None):
        """Initialize analytics service"""
        self.data_directory = data_directory or os.path.join(
            os.path.dirname(__file__), "..", "..", "data", "reports"
        )
        self._cache = {}
    
    def _load_report(self, report_type: str) -> Optional[pd.DataFrame]:
        """Load and cache report data"""
        if report_type in self._cache:
            return self._cache[report_type]
        
        filepath = os.path.join(self.data_directory, f"{report_type}_report.csv")
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            self._cache[report_type] = df
            return df
        return None
    
    def _parse_currency(self, value: str) -> float:
        """Parse currency string to float"""
        if isinstance(value, (int, float)):
            return float(value)
        return float(str(value).replace('$', '').replace(',', ''))
    
    def get_overview_metrics(self) -> Dict[str, Any]:
        """Get high-level dashboard metrics"""
        auth_df = self._load_report("authorization")
        settlement_df = self._load_report("settlement")
        clearing_df = self._load_report("clearing")
        
        metrics = {
            "authorization": {},
            "settlement": {},
            "clearing": {},
            "cross_analysis": {}
        }
        
        # Authorization metrics
        if auth_df is not None:
            auth_df['amount_num'] = auth_df['amount'].apply(self._parse_currency)
            approved = auth_df[auth_df['response_code'] == '00']
            declined = auth_df[auth_df['response_code'] != '00']
            
            metrics["authorization"] = {
                "total_transactions": len(auth_df),
                "approved_count": len(approved),
                "declined_count": len(declined),
                "approval_rate": round(len(approved) / len(auth_df) * 100, 2),
                "total_approved_amount": round(approved['amount_num'].sum(), 2),
                "average_transaction": round(auth_df['amount_num'].mean(), 2),
                "by_scheme": auth_df['card_scheme'].value_counts().to_dict(),
                "decline_reasons": declined['decline_reason'].value_counts().to_dict() if len(declined) > 0 else {}
            }
        
        # Settlement metrics
        if settlement_df is not None:
            for col in ['gross_amount', 'net_amount', 'interchange_fee', 'scheme_fee']:
                if col in settlement_df.columns:
                    settlement_df[f'{col}_num'] = settlement_df[col].apply(self._parse_currency)
            
            metrics["settlement"] = {
                "total_batches": len(settlement_df),
                "total_gross": round(settlement_df['gross_amount_num'].sum(), 2),
                "total_net": round(settlement_df['net_amount_num'].sum(), 2),
                "total_interchange_fees": round(settlement_df['interchange_fee_num'].sum(), 2),
                "total_scheme_fees": round(settlement_df['scheme_fee_num'].sum(), 2),
                "total_transaction_count": int(settlement_df['transaction_count'].sum()),
                "by_scheme": settlement_df.groupby('card_scheme')['gross_amount_num'].sum().to_dict(),
                "by_status": settlement_df['settlement_status'].value_counts().to_dict()
            }
        
        # Clearing metrics
        if clearing_df is not None:
            for col in ['transaction_amount', 'interchange_fee', 'scheme_fee']:
                if col in clearing_df.columns:
                    clearing_df[f'{col}_num'] = clearing_df[col].apply(self._parse_currency)
            
            metrics["clearing"] = {
                "total_records": len(clearing_df),
                "total_cleared_amount": round(clearing_df['transaction_amount_num'].sum(), 2),
                "total_interchange": round(clearing_df['interchange_fee_num'].sum(), 2),
                "by_status": clearing_df['clearing_status'].value_counts().to_dict(),
                "by_pos_mode": clearing_df['pos_entry_mode'].value_counts().to_dict()
            }
        
        # Cross-analysis
        if auth_df is not None and settlement_df is not None:
            auth_approved_total = metrics["authorization"].get("total_approved_amount", 0)
            settlement_gross = metrics["settlement"].get("total_gross", 0)
            
            metrics["cross_analysis"] = {
                "auth_to_settlement_ratio": round(settlement_gross / auth_approved_total * 100, 2) if auth_approved_total > 0 else 0,
                "fee_percentage": round(
                    (metrics["settlement"].get("total_interchange_fees", 0) + 
                     metrics["settlement"].get("total_scheme_fees", 0)) / 
                    settlement_gross * 100, 3
                ) if settlement_gross > 0 else 0
            }
        
        return metrics
    
    def get_trend_data(self, report_type: str, metric: str, group_by: str = "date") -> Dict[str, Any]:
        """Get time-series trend data for charting"""
        df = self._load_report(report_type)
        if df is None:
            return {"error": f"Report type '{report_type}' not found"}
        
        # Identify date column
        date_columns = ['timestamp', 'batch_date', 'transaction_date', 'settlement_date']
        date_col = None
        for col in date_columns:
            if col in df.columns:
                date_col = col
                break
        
        if date_col is None:
            return {"error": "No date column found in report"}
        
        # Parse dates
        df['date'] = pd.to_datetime(df[date_col]).dt.date
        
        # Calculate metric
        if metric == "count":
            trend = df.groupby('date').size()
        elif metric == "amount":
            amount_col = next((c for c in df.columns if 'amount' in c.lower()), None)
            if amount_col:
                df['amount_num'] = df[amount_col].apply(self._parse_currency)
                trend = df.groupby('date')['amount_num'].sum()
            else:
                return {"error": "No amount column found"}
        elif metric == "approval_rate":
            if 'response_code' in df.columns:
                trend = df.groupby('date').apply(
                    lambda x: (x['response_code'] == '00').sum() / len(x) * 100
                )
            else:
                return {"error": "No response_code column for approval rate"}
        else:
            return {"error": f"Unknown metric: {metric}"}
        
        return {
            "labels": [str(d) for d in trend.index],
            "values": [round(v, 2) for v in trend.values],
            "metric": metric,
            "report_type": report_type
        }
    
    def get_scheme_comparison(self) -> Dict[str, Any]:
        """Compare metrics by card scheme"""
        auth_df = self._load_report("authorization")
        settlement_df = self._load_report("settlement")
        
        comparison = {"visa": {}, "mastercard": {}}
        
        if auth_df is not None:
            auth_df['amount_num'] = auth_df['amount'].apply(self._parse_currency)
            
            for scheme in ['Visa', 'Mastercard']:
                scheme_data = auth_df[auth_df['card_scheme'] == scheme]
                approved = scheme_data[scheme_data['response_code'] == '00']
                
                comparison[scheme.lower()]["authorization"] = {
                    "total_transactions": len(scheme_data),
                    "approval_rate": round(len(approved) / len(scheme_data) * 100, 2) if len(scheme_data) > 0 else 0,
                    "total_amount": round(approved['amount_num'].sum(), 2)
                }
        
        if settlement_df is not None:
            for col in ['gross_amount', 'net_amount', 'interchange_fee']:
                settlement_df[f'{col}_num'] = settlement_df[col].apply(self._parse_currency)
            
            for scheme in ['Visa', 'Mastercard']:
                scheme_data = settlement_df[settlement_df['card_scheme'] == scheme]
                
                comparison[scheme.lower()]["settlement"] = {
                    "total_batches": len(scheme_data),
                    "gross_amount": round(scheme_data['gross_amount_num'].sum(), 2),
                    "net_amount": round(scheme_data['net_amount_num'].sum(), 2),
                    "interchange_fees": round(scheme_data['interchange_fee_num'].sum(), 2)
                }
        
        return comparison
    
    def get_merchant_analysis(self) -> Dict[str, Any]:
        """Analyze performance by merchant"""
        auth_df = self._load_report("authorization")
        settlement_df = self._load_report("settlement")
        
        if auth_df is None and settlement_df is None:
            return {"error": "No report data available"}
        
        merchants = {}
        
        if auth_df is not None:
            auth_df['amount_num'] = auth_df['amount'].apply(self._parse_currency)
            
            for merchant_id in auth_df['merchant_id'].unique():
                merchant_data = auth_df[auth_df['merchant_id'] == merchant_id]
                approved = merchant_data[merchant_data['response_code'] == '00']
                
                merchants[merchant_id] = {
                    "name": merchant_data['merchant_name'].iloc[0] if 'merchant_name' in merchant_data.columns else merchant_id,
                    "total_transactions": len(merchant_data),
                    "approved_transactions": len(approved),
                    "approval_rate": round(len(approved) / len(merchant_data) * 100, 2),
                    "total_authorized_amount": round(approved['amount_num'].sum(), 2)
                }
        
        # Sort by total amount
        sorted_merchants = dict(sorted(
            merchants.items(),
            key=lambda x: x[1].get('total_authorized_amount', 0),
            reverse=True
        ))
        
        return {"merchants": sorted_merchants}
    
    def get_decline_analysis(self) -> Dict[str, Any]:
        """Analyze transaction declines"""
        auth_df = self._load_report("authorization")
        
        if auth_df is None:
            return {"error": "Authorization report not available"}
        
        auth_df['amount_num'] = auth_df['amount'].apply(self._parse_currency)
        declined = auth_df[auth_df['response_code'] != '00']
        
        if len(declined) == 0:
            return {"message": "No declined transactions found"}
        
        return {
            "total_declines": len(declined),
            "decline_rate": round(len(declined) / len(auth_df) * 100, 2),
            "by_reason": declined['decline_reason'].value_counts().to_dict(),
            "by_scheme": declined['card_scheme'].value_counts().to_dict(),
            "by_merchant": declined.groupby('merchant_name').size().to_dict() if 'merchant_name' in declined.columns else {},
            "total_declined_amount": round(declined['amount_num'].sum(), 2),
            "average_declined_amount": round(declined['amount_num'].mean(), 2)
        }
