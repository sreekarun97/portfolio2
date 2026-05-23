import math

# Category classification for the 50/30/20 budgeting rule
NEEDS_CATEGORIES = ["Utilities & Housing", "Groceries", "Health & Fitness"]
WANTS_CATEGORIES = ["Eating Out", "Subscriptions", "Travel & Transport", "Entertainment", "Shopping"]

def analyze_expenses(expenses: list, monthly_income: float) -> dict:
    """
    Analyzes a list of expenses against a monthly income.
    Returns standard budget stats, 50/30/20 breakdown, and alerts.
    """
    total_spent = sum(e["amount"] for e in expenses)
    
    # Calculate spending by category
    category_totals = {}
    for e in expenses:
        cat = e["category"]
        category_totals[cat] = category_totals.get(cat, 0.0) + e["amount"]
        
    # Group into Needs vs Wants vs Savings
    needs_spent = sum(category_totals.get(c, 0.0) for c in NEEDS_CATEGORIES)
    # Any 'Others' or uncategorized are classified under Wants to be conservative
    wants_spent = total_spent - needs_spent
    
    actual_savings = max(0.0, monthly_income - total_spent)
    savings_rate = (actual_savings / monthly_income) * 100 if monthly_income > 0 else 0
    
    # 50/30/20 Ideal allocations
    target_needs = monthly_income * 0.50
    target_wants = monthly_income * 0.30
    target_savings = monthly_income * 0.20
    
    # Financial Health Score calculation
    # Base is 100 points
    score = 100
    deductions = 0
    
    if needs_spent > target_needs:
        # Deduct proportional to overspent needs
        deductions += ((needs_spent - target_needs) / target_needs) * 30
    if wants_spent > target_wants:
        deductions += ((wants_spent - target_wants) / target_wants) * 40
    if actual_savings < target_savings:
        deductions += ((target_savings - actual_savings) / target_savings) * 30
        
    score = max(0, min(100, int(score - deductions)))
    
    # Map score to grade
    if score >= 90:
        grade = "A+"
        status = "Excellent"
        color = "emerald"
    elif score >= 80:
        grade = "B"
        status = "Healthy"
        color = "green"
    elif score >= 70:
        grade = "C"
        status = "Cautious"
        color = "amber"
    elif score >= 50:
        grade = "D"
        status = "High Risk"
        color = "orange"
    else:
        grade = "F"
        status = "Critical Overspending"
        color = "red"

    # Generate Alerts
    alerts = []
    
    # Check Needs
    if needs_spent > target_needs:
        pct = (needs_spent / monthly_income) * 100 if monthly_income > 0 else 0
        alerts.append({
            "type": "warning",
            "title": "Needs Budget Exceeded",
            "message": f"Your essential needs absorb {pct:.1f}% of your income (Ideal: 50%). Target: ${target_needs:.2f}, Spent: ${needs_spent:.2f}."
        })
        
    # Check Wants
    if wants_spent > target_wants:
        pct = (wants_spent / monthly_income) * 100 if monthly_income > 0 else 0
        alerts.append({
            "type": "warning",
            "title": "Wants Overspending Alert",
            "message": f"Non-essential wants consume {pct:.1f}% of your budget (Ideal: 30%). Target: ${target_wants:.2f}, Spent: ${wants_spent:.2f}."
        })
        
    # Specific Category Flags
    for cat, total in category_totals.items():
        cat_pct = (total / monthly_income) * 100 if monthly_income > 0 else 0
        
        if cat == "Eating Out" and cat_pct > 10:
            alerts.append({
                "type": "caution",
                "title": "High Restaurant/Cafe Spending",
                "message": f"You spent ${total:.2f} ({cat_pct:.1f}% of income) on dining out. Cooking at home can save up to 70% of this cost."
            })
        elif cat == "Shopping" and cat_pct > 12:
            alerts.append({
                "type": "caution",
                "title": "Impulse Buying Alert",
                "message": f"Shopping accounts for ${total:.2f} ({cat_pct:.1f}% of income). We recommend a 48-hour cool-down rule before purchases."
            })
        elif cat == "Subscriptions" and total > 75:
            alerts.append({
                "type": "caution",
                "title": "Subscription Accumulation",
                "message": f"You have ${total:.2f} in active monthly subscriptions. Check for overlapping streaming, SaaS, or unused memberships."
            })
        elif cat == "Travel & Transport" and cat_pct > 12:
            alerts.append({
                "type": "caution",
                "title": "Elevated Transport Expenses",
                "message": f"Transit/ridesharing costs stand at ${total:.2f}. Consider consolidating Uber trips or exploring local mass transit."
            })
            
    if len(alerts) == 0:
        alerts.append({
            "type": "success",
            "title": "Impeccable Budget Discipline",
            "message": "Outstanding work! All expense streams are perfectly locked within healthy, wealth-accumulating boundaries."
        })

    return {
        "total_spent": total_spent,
        "actual_savings": actual_savings,
        "savings_rate": savings_rate,
        "score": score,
        "grade": grade,
        "status": status,
        "color": color,
        "breakdown": {
            "needs": {
                "spent": needs_spent,
                "pct": (needs_spent / monthly_income) * 100 if monthly_income > 0 else 0,
                "target": target_needs,
                "diff": needs_spent - target_needs
            },
            "wants": {
                "spent": wants_spent,
                "pct": (wants_spent / monthly_income) * 100 if monthly_income > 0 else 0,
                "target": target_wants,
                "diff": wants_spent - target_wants
            },
            "savings": {
                "spent": actual_savings,
                "pct": (actual_savings / monthly_income) * 100 if monthly_income > 0 else 0,
                "target": target_savings,
                "diff": actual_savings - target_savings
            }
        },
        "category_totals": category_totals,
        "alerts": alerts
    }

def get_actionable_suggestions(analysis: dict) -> list:
    """
    Generates dynamic suggestions and money-saving hacks based on category overspending,
    using estimated online pricing/saving averages.
    """
    suggestions = []
    category_totals = analysis["category_totals"]
    
    # 1. Eating Out Hack
    eating_out_total = category_totals.get("Eating Out", 0.0)
    if eating_out_total > 150:
        cook_savings = eating_out_total * 0.70 # average savings cooking at home
        suggestions.append({
            "category": "Eating Out",
            "saving_potential": cook_savings,
            "suggestion": "Prep Meals at Home",
            "details": f"You spent ${eating_out_total:.2f} on dining out and cafes. According to consumer pricing indices, cooking at home is 70% cheaper than dining out. Substituting just half of these meals saves you **${cook_savings/2:.2f}/month**!"
        })
        
    # 2. Grocery Optimization
    grocery_total = category_totals.get("Groceries", 0.0)
    if grocery_total > 300:
        grocery_savings = grocery_total * 0.18 # average bulk-buying/discount club savings
        suggestions.append({
            "category": "Groceries",
            "saving_potential": grocery_savings,
            "suggestion": "Smart Bulk Shopping",
            "details": f"Groceries cost you ${grocery_total:.2f} this period. Consumer reports show shopping at discount outlets (e.g. Costco, Aldi, or Lidl) and buying store brands reduces grocery bills by 15-20%, putting **${grocery_savings:.2f}** back in your pocket."
        })

    # 3. Subscriptions Consolidation
    subs_total = category_totals.get("Subscriptions", 0.0)
    if subs_total > 40:
        sub_savings = 15.00 # average unused or duplicate subscription
        suggestions.append({
            "category": "Subscriptions",
            "saving_potential": sub_savings * 12, # annual savings shown
            "suggestion": "Prune Streaming & SaaS memberships",
            "details": f"Streaming, apps, and memberships set you back ${subs_total:.2f} monthly. Auditing and cancelling just one unused $15 subscription (like a secondary video streaming or cloud tier) saves **$180.00 annually**."
        })

    # 4. Uber/Transit Pool
    transit_total = category_totals.get("Travel & Transport", 0.0)
    if transit_total > 100:
        transit_savings = transit_total * 0.30
        suggestions.append({
            "category": "Travel & Transport",
            "saving_potential": transit_savings,
            "suggestion": "Consolidate Rideshare & Petrol Trips",
            "details": f"You spent ${transit_total:.2f} on transit/petrol. Consolidating separate errands into single routes, using transit cards, or sharing rides can reduce transit cost by 30%, saving you **${transit_savings:.2f}/month**."
        })

    # 5. Default Wealth Hack (if everything is perfect)
    if not suggestions:
        suggestions.append({
            "category": "Savings",
            "saving_potential": 100.0,
            "suggestion": "Automated Investment Setup",
            "details": "Congratulations on perfect budget adherence! We recommend setting up an automatic recurring transfer of $100/month directly into an index fund to put your surplus cash to work automatically."
        })
        
    return suggestions

def project_compound_wealth(monthly_deposit: float, annual_return_rate: float = 8.0, years: int = 25) -> list:
    """
    Projects the future value of compounding monthly savings over time.
    Formula: FV = P * [ ((1 + r/n)^(nt) - 1) / (r/n) ]
    Where n = 12 (monthly compounding)
    Returns a list of tuples: (year, invested_capital, total_wealth)
    """
    if monthly_deposit <= 0:
        return [(y, 0.0, 0.0) for y in range(0, years + 1)]
        
    r = annual_return_rate / 100.0
    n = 12
    projections = [(0, 0.0, 0.0)]
    
    for y in range(1, years + 1):
        t = y
        # Compound formula for monthly additions
        total_wealth = monthly_deposit * (((1 + r/n)**(n * t) - 1) / (r/n))
        invested = monthly_deposit * n * y
        projections.append((y, round(invested, 2), round(total_wealth, 2)))
        
    return projections
