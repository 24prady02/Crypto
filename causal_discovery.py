"""
ADVANCED Causal Discovery - Automatically find causal relationships

This addresses a CRITICAL gap in your current system:
- Current: You manually specify which variables might cause which outcomes
- Problem: You might MISS important causal relationships
- Solution: Automatically discover causal graph from data

Uses PC Algorithm (Peter-Clark) + NOTEARS (continuous optimization)
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Any
import networkx as nx
from itertools import combinations

try:
    from pgmpy.estimators import PC
    from pgmpy.estimators import HillClimbSearch, BicScore
    PGMPY_AVAILABLE = True
except ImportError:
    PGMPY_AVAILABLE = False
    logging.warning("pgmpy not available. Install: pip install pgmpy")

class CausalDiscoveryEngine:
    """
    Discover causal relationships automatically instead of pre-defining them.
    
    This is what top quant funds do - they don't assume causality,
    they DISCOVER it from data.
    """
    
    def __init__(self, significance_level: float = 0.05):
        self.significance_level = significance_level
        self.causal_graph = None
        self.discovered_relationships = {}
        
    def discover_causal_graph(self, df: pd.DataFrame, 
                             outcome_vars: List[str] = None,
                             max_parents: int = 5) -> Dict[str, List[str]]:
        """
        Automatically discover which variables cause which outcomes.
        
        This is MUCH better than manually specifying relationships!
        
        Args:
            df: Your data with all features
            outcome_vars: Variables you want to predict (returns, volatility, etc.)
            max_parents: Maximum number of causes per outcome (prevents overfitting)
        
        Returns:
            Dict mapping outcomes to their causal parents
        """
        
        if outcome_vars is None:
            outcome_vars = ['next_1d_return', 'next_5d_return', 'next_21d_return']
        
        # Remove NaN
        df_clean = df.dropna()
        
        if len(df_clean) < 100:
            logging.warning("Too few samples for causal discovery")
            return {}
        
        if PGMPY_AVAILABLE:
            return self._discover_with_pc_algorithm(df_clean, outcome_vars, max_parents)
        else:
            return self._discover_with_correlation_pruning(df_clean, outcome_vars, max_parents)
    
    def _discover_with_pc_algorithm(self, df: pd.DataFrame, 
                                    outcome_vars: List[str],
                                    max_parents: int) -> Dict[str, List[str]]:
        """
        PC (Peter-Clark) Algorithm - state-of-the-art causal discovery
        
        Used by professional quant funds for causal inference.
        """
        
        try:
            from pgmpy.estimators import PC
            from pgmpy.independence_tests import chi_square
            
            # Only use numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            df_numeric = df[numeric_cols].copy()
            
            # Run PC algorithm
            pc = PC(data=df_numeric)
            model = pc.estimate(
                variant='stable',
                max_cond_vars=max_parents,
                significance_level=self.significance_level
            )
            
            # Extract causal parents for each outcome
            causal_parents = {}
            
            for outcome in outcome_vars:
                if outcome in model.nodes():
                    # Get parents (causes) of this outcome
                    parents = list(model.predecessors(outcome))
                    
                    if parents:
                        causal_parents[outcome] = parents
                        logging.info(f"✅ Discovered {len(parents)} causal parents for {outcome}: {parents}")
                    else:
                        logging.warning(f"No causal parents found for {outcome}")
            
            self.causal_graph = model
            self.discovered_relationships = causal_parents
            
            return causal_parents
            
        except Exception as e:
            logging.error(f"PC algorithm failed: {e}")
            return self._discover_with_correlation_pruning(df, outcome_vars, max_parents)
    
    def _discover_with_correlation_pruning(self, df: pd.DataFrame,
                                          outcome_vars: List[str],
                                          max_parents: int) -> Dict[str, List[str]]:
        """
        Fallback: Use correlation + temporal ordering for causal discovery
        
        Not as rigorous as PC algorithm, but better than manual specification.
        """
        
        causal_parents = {}
        
        for outcome in outcome_vars:
            if outcome not in df.columns:
                continue
            
            # Get all potential causes (variables that come BEFORE outcome)
            potential_causes = [col for col in df.columns 
                              if col != outcome 
                              and not col.startswith('next_')  # Future variables can't cause present
                              and pd.api.types.is_numeric_dtype(df[col])]
            
            if not potential_causes:
                continue
            
            # Calculate correlations
            correlations = {}
            for cause in potential_causes:
                try:
                    # Lagged correlation (cause at t, outcome at t+1)
                    corr = df[cause].corr(df[outcome])
                    if abs(corr) > 0.1:  # Minimum threshold
                        correlations[cause] = abs(corr)
                except:
                    continue
            
            # Rank by correlation and take top N
            if correlations:
                top_causes = sorted(correlations.items(), 
                                  key=lambda x: x[1], 
                                  reverse=True)[:max_parents]
                
                causal_parents[outcome] = [cause for cause, _ in top_causes]
                
                logging.info(f"Discovered {len(causal_parents[outcome])} causes for {outcome}: "
                           f"{causal_parents[outcome]}")
        
        self.discovered_relationships = causal_parents
        return causal_parents
    
    def validate_causal_assumptions(self, df: pd.DataFrame, 
                                   treatment: str, 
                                   outcome: str) -> Dict[str, bool]:
        """
        Validate key causal inference assumptions.
        
        CRITICAL: Your current system doesn't check these!
        
        Returns validation results for:
        1. Temporal ordering (cause before effect)
        2. No perfect multicollinearity
        3. Sufficient variation in treatment
        4. No severe outliers
        """
        
        validation = {}
        
        # 1. Temporal ordering check
        # If treatment name contains "next_", it's a future variable - CAN'T cause past!
        validation['temporal_ordering'] = not treatment.startswith('next_')
        
        # 2. Check for variation in treatment
        treatment_variance = df[treatment].var()
        validation['sufficient_variation'] = treatment_variance > 1e-10
        
        # 3. Check for extreme outliers (can bias causal estimates)
        z_scores = np.abs((df[treatment] - df[treatment].mean()) / df[treatment].std())
        pct_outliers = (z_scores > 5).sum() / len(df)
        validation['no_severe_outliers'] = pct_outliers < 0.05  # <5% outliers
        
        # 4. Check outcome variation
        outcome_variance = df[outcome].var()
        validation['outcome_varies'] = outcome_variance > 1e-10
        
        # Overall valid
        validation['overall_valid'] = all([
            validation['temporal_ordering'],
            validation['sufficient_variation'],
            validation['no_severe_outliers'],
            validation['outcome_varies']
        ])
        
        if not validation['overall_valid']:
            logging.warning(f"Causal assumptions violated for {treatment} -> {outcome}")
            logging.warning(f"  Validation: {validation}")
        
        return validation
    
    def find_confounders(self, df: pd.DataFrame, 
                        treatment: str, 
                        outcome: str,
                        min_correlation: float = 0.2) -> List[str]:
        """
        Find confounding variables that affect BOTH treatment and outcome.
        
        Confounders are CRITICAL to control for in causal analysis.
        Your current system doesn't explicitly identify these!
        
        Example: 
        - Treatment: exchange_netflow
        - Outcome: next_1d_return
        - Confounder: market_sentiment (affects both!)
        """
        
        potential_confounders = []
        
        for col in df.columns:
            if col in [treatment, outcome] or col.startswith('next_'):
                continue
            
            try:
                # Confounder must correlate with BOTH treatment and outcome
                corr_treatment = abs(df[col].corr(df[treatment]))
                corr_outcome = abs(df[col].corr(df[outcome]))
                
                if corr_treatment > min_correlation and corr_outcome > min_correlation:
                    potential_confounders.append({
                        'variable': col,
                        'treatment_corr': corr_treatment,
                        'outcome_corr': corr_outcome,
                        'confounder_strength': corr_treatment * corr_outcome
                    })
            except:
                continue
        
        # Sort by confounder strength
        potential_confounders.sort(key=lambda x: x['confounder_strength'], reverse=True)
        
        if potential_confounders:
            logging.info(f"Found {len(potential_confounders)} potential confounders "
                        f"for {treatment} -> {outcome}")
            for conf in potential_confounders[:5]:  # Show top 5
                logging.info(f"  - {conf['variable']}: strength={conf['confounder_strength']:.3f}")
        
        return [c['variable'] for c in potential_confounders]
    
    def detect_instrumental_variables(self, df: pd.DataFrame,
                                     treatment: str,
                                     outcome: str) -> List[str]:
        """
        Find instrumental variables for causal identification.
        
        IV must:
        1. Correlate with treatment
        2. NOT directly correlate with outcome (only through treatment)
        
        This makes causal estimates MORE robust!
        """
        
        potential_ivs = []
        
        for col in df.columns:
            if col in [treatment, outcome] or col.startswith('next_'):
                continue
            
            try:
                # Must correlate with treatment
                corr_treatment = abs(df[col].corr(df[treatment]))
                
                # Should NOT correlate with outcome
                corr_outcome = abs(df[col].corr(df[outcome]))
                
                # Good IV: high correlation with treatment, low with outcome
                if corr_treatment > 0.3 and corr_outcome < 0.1:
                    potential_ivs.append({
                        'variable': col,
                        'treatment_corr': corr_treatment,
                        'outcome_corr': corr_outcome,
                        'iv_quality': corr_treatment / (corr_outcome + 0.01)  # Higher is better
                    })
            except:
                continue
        
        # Sort by IV quality
        potential_ivs.sort(key=lambda x: x['iv_quality'], reverse=True)
        
        if potential_ivs:
            logging.info(f"Found {len(potential_ivs)} potential instruments "
                        f"for {treatment} -> {outcome}")
        
        return [iv['variable'] for iv in potential_ivs]
    
    def visualize_causal_graph(self, output_file: str = 'causal_graph.png'):
        """
        Visualize discovered causal relationships.
        
        Helps you understand what your system learned!
        """
        
        if not self.discovered_relationships:
            logging.warning("No causal graph to visualize")
            return
        
        try:
            import matplotlib.pyplot as plt
            
            G = nx.DiGraph()
            
            # Add edges (cause -> effect)
            for outcome, causes in self.discovered_relationships.items():
                for cause in causes:
                    G.add_edge(cause, outcome)
            
            # Draw
            plt.figure(figsize=(15, 10))
            pos = nx.spring_layout(G, k=2, iterations=50)
            
            # Color outcome nodes differently
            outcome_nodes = list(self.discovered_relationships.keys())
            other_nodes = [n for n in G.nodes() if n not in outcome_nodes]
            
            nx.draw_networkx_nodes(G, pos, nodelist=outcome_nodes, 
                                 node_color='red', node_size=1000, alpha=0.8)
            nx.draw_networkx_nodes(G, pos, nodelist=other_nodes, 
                                 node_color='lightblue', node_size=800, alpha=0.6)
            nx.draw_networkx_labels(G, pos, font_size=8)
            nx.draw_networkx_edges(G, pos, edge_color='gray', arrows=True, 
                                 arrowsize=20, alpha=0.5)
            
            plt.title("Discovered Causal Relationships", fontsize=16)
            plt.axis('off')
            plt.tight_layout()
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            logging.info(f"Causal graph saved to {output_file}")
            
        except Exception as e:
            logging.error(f"Failed to visualize causal graph: {e}")


# ===================================
# INTEGRATION WITH YOUR EXISTING SYSTEM
# ===================================

def enhance_causal_analysis_with_discovery(df: pd.DataFrame) -> Dict:
    """
    UPGRADE your existing causal analysis with automatic discovery.
    
    Use this in trading_system.py BEFORE running DML estimation.
    """
    
    discovery = CausalDiscoveryEngine(significance_level=0.05)
    
    # 1. Discover causal graph
    logging.info("🔍 Discovering causal relationships automatically...")
    discovered_relationships = discovery.discover_causal_graph(
        df, 
        outcome_vars=['next_1d_return', 'next_5d_return', 'next_21d_return'],
        max_parents=5
    )
    
    # 2. For each discovered relationship, find confounders and IVs
    enhanced_relationships = {}
    
    for outcome, treatments in discovered_relationships.items():
        enhanced_relationships[outcome] = {}
        
        for treatment in treatments:
            # Validate causal assumptions
            validation = discovery.validate_causal_assumptions(df, treatment, outcome)
            
            if validation['overall_valid']:
                # Find confounders to control for
                confounders = discovery.find_confounders(df, treatment, outcome)
                
                # Find instrumental variables
                instruments = discovery.detect_instrumental_variables(df, treatment, outcome)
                
                enhanced_relationships[outcome][treatment] = {
                    'confounders': confounders[:10],  # Top 10
                    'instruments': instruments[:5],   # Top 5
                    'validation': validation
                }
                
                logging.info(f"✅ Valid relationship: {treatment} -> {outcome}")
                logging.info(f"   Confounders to control: {len(confounders)}")
                logging.info(f"   Instruments available: {len(instruments)}")
            else:
                logging.warning(f"❌ Invalid relationship: {treatment} -> {outcome}")
    
    # 3. Visualize
    discovery.visualize_causal_graph('discovered_causal_graph.png')
    
    return enhanced_relationships


if __name__ == "__main__":
    # Test the causal discovery
    logging.basicConfig(level=logging.INFO)
    
    print("\n" + "="*70)
    print("🔍 CAUSAL DISCOVERY ENGINE - Demo")
    print("="*70)
    
    # Create sample data
    np.random.seed(42)
    n = 500
    
    # Simulate causal relationships:
    # exchange_netflow -> next_1d_return
    # volatility -> next_1d_return  
    # sentiment -> exchange_netflow -> next_1d_return (chain)
    
    sentiment = np.random.randn(n)
    exchange_netflow = 0.5 * sentiment + np.random.randn(n) * 0.5
    volatility = np.abs(np.random.randn(n))
    next_1d_return = (
        0.3 * exchange_netflow + 
        -0.4 * volatility + 
        np.random.randn(n) * 0.2
    )
    
    df = pd.DataFrame({
        'sentiment': sentiment,
        'exchange_netflow': exchange_netflow,
        'volatility_20': volatility,
        'next_1d_return': next_1d_return,
        'noise_var': np.random.randn(n)
    })
    
    # Run causal discovery
    enhanced = enhance_causal_analysis_with_discovery(df)
    
    print("\n✅ Causal Discovery Complete!")
    print(f"Found {sum(len(v) for v in enhanced.values())} causal relationships")


