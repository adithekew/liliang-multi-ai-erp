"""Pure decision-support calculation; never writes orders, stock or supplier data."""
import math

def recommendation(*, demand_over_protection_period_kg, safety_stock_kg,
                   on_hand_kg, confirmed_inbound_kg, backorders_kg,
                   pack_size_kg, minimum_order_kg=0):
    """Periodic review order-up-to suggestion.
    Forecast and safety stock must cover the review + lead-time period in consistent units.
    Inbound must be eligible within that horizon; backorders must not be double counted.
    """
    args=[demand_over_protection_period_kg,safety_stock_kg,on_hand_kg,
          confirmed_inbound_kg,backorders_kg,pack_size_kg,minimum_order_kg]
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<0 for x in args):
        raise ValueError("All inputs must be finite nonnegative quantities in kg")
    if pack_size_kg<=0:
        raise ValueError("Pack size must be positive")
    target=demand_over_protection_period_kg+safety_stock_kg
    position=on_hand_kg+confirmed_inbound_kg-backorders_kg
    gap=max(0.,target-position)
    order=math.ceil(max(gap,minimum_order_kg)/pack_size_kg)*pack_size_kg if gap>0 else 0.
    return {"target_inventory_kg":target,"inventory_position_kg":position,
            "net_requirement_kg":gap,"suggested_order_kg":order,
            "status":"HUMAN_REVIEW_REQUIRED","auto_reorder":False,
            "inventory_impact_validated":False}
