"""Multi-mode optimization"""

from optimization.brute_force import optimize_brute_force

def optimize_mode_1_min_cost(catalog, inputs):
    """Mode 1: Minimize total cost"""
    print("\n=== MODE 1: MINIMUM COST ===")
    best, all_feasible = optimize_brute_force(catalog, inputs, objective='cost')
    return best, all_feasible

def optimize_mode_2_lexicographic(catalog, inputs, tolerance=0.10):
    """
    Mode 2: Lexicographic (cost-first, then compactness)
    
    Args:
        tolerance: Cost tolerance (default 10%)
    """
    print("\n=== MODE 2: LEXICOGRAPHIC (COST-FIRST, THEN COMPACTNESS) ===")
    
    # Stage 1: Find minimum cost
    print("Stage 1: Finding minimum cost...")
    min_cost_solution, all_feasible = optimize_brute_force(catalog, inputs, objective='cost')
    min_cost = min_cost_solution.cost_total
    
    print(f"Minimum cost: ${min_cost:.0f}")
    print(f"Area at min cost: {min_cost_solution.area_total:.2f} m²")
    
    # Stage 2: Minimize area within cost constraint
    max_cost = min_cost * (1 + tolerance)
    print(f"\nStage 2: Minimizing area with cost ≤ ${max_cost:.0f} ({tolerance*100:.0f}% tolerance)")
    
    cost_constrained = [s for s in all_feasible if s.cost_total <= max_cost]
    print(f"Configurations within cost constraint: {len(cost_constrained)}")
    
    if len(cost_constrained) == 0:
        print("Warning: No solutions within tolerance, returning min cost solution")
        return min_cost_solution, all_feasible
    
    best = min(cost_constrained, key=lambda x: x.area_total)
    
    print(f"\nOptimal solution:")
    print(f"  Cost: ${best.cost_total:.0f} (+${best.cost_total - min_cost:.0f}, +{(best.cost_total/min_cost - 1)*100:.1f}%)")
    print(f"  Area: {best.area_total:.2f} m² (-{min_cost_solution.area_total - best.area_total:.2f} m², -{(1 - best.area_total/min_cost_solution.area_total)*100:.1f}%)")
    
    return best, all_feasible

def optimize_mode_3_weighted(catalog, inputs, lambda_area=None):
    """
    Mode 3: Weighted multi-objective
    
    Args:
        lambda_area: Weight for area ($/m²). If None, calculated from baseline.
    """
    print("\n=== MODE 3: WEIGHTED MULTI-OBJECTIVE ===")
    
    # Get baseline to calculate default lambda
    print("Calculating baseline (min cost) for default lambda...")
    baseline, all_feasible = optimize_brute_force(catalog, inputs, objective='cost')
    
    lambda_default = baseline.cost_total / baseline.area_total
    
    if lambda_area is None:
        lambda_area = lambda_default
    
    print(f"\nBaseline solution:")
    print(f"  Cost: ${baseline.cost_total:.0f}")
    print(f"  Area: {baseline.area_total:.2f} m²")
    print(f"  Implied λ: ${lambda_default:.0f}/m²")
    print(f"\nUsing λ = ${lambda_area:.0f}/m²")
    
    # Calculate weighted objective for all feasible
    for sol in all_feasible:
        sol.weighted_objective = sol.cost_total + lambda_area * sol.area_total
    
    # Find best
    best = min(all_feasible, key=lambda x: x.weighted_objective)
    
    print(f"\nOptimal solution:")
    print(f"  Cost: ${best.cost_total:.0f}")
    print(f"  Area: {best.area_total:.2f} m²")
    print(f"  Weighted objective: ${best.weighted_objective:.0f}")
    
    if best.config.config_id != baseline.config.config_id:
        print(f"\nComparison to baseline:")
        print(f"  Cost: {best.cost_total - baseline.cost_total:+.0f} ({(best.cost_total/baseline.cost_total - 1)*100:+.1f}%)")
        print(f"  Area: {best.area_total - baseline.area_total:+.2f} m² ({(best.area_total/baseline.area_total - 1)*100:+.1f}%)")
    
    return best, all_feasible
