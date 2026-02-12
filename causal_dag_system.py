"""
Advanced Causal DAG Discovery and Management System
Implements multiple causal discovery algorithms and dynamic weighting
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')

# Causal discovery libraries
try:
    from causal_discovery import PC, GES, FCI
    from causal_discovery.utils import IndependenceTest
    from causal_discovery.utils import IndependenceTestResult
except ImportError:
    print("causal_discovery not available, using alternative implementations")

try:
    from lingam import VARLiNGAM, DirectLiNGAM
except ImportError:
    print("lingam not available, using alternative implementations")

try:
    from pgmpy.estimators import PC as PGMPY_PC
    from pgmpy.estimators import HillClimbSearch
    from pgmpy.estimators import BicScore
except ImportError:
    print("pgmpy not available, using alternative implementations")

try:
    from causalml.inference.meta import LRSRegressor, XGBTRegressor, MLPTRegressor
    from causalml.inference.tree import UpliftTreeClassifier, UpliftRandomForestClassifier
    from causalml.dataset import synthetic_data
    from causalml.propensity import ElasticNetPropensityModel
    CAUSALML_AVAILABLE = True
except ImportError:
    print("causalml not available, using alternative implementations")
    CAUSALML_AVAILABLE = False

from config import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CausalRelationship:
    """Represents a causal relationship between two variables"""
    cause: str
    effect: str
    strength: float
    confidence: float
    algorithm: str
    p_value: float
    lag: int = 0
    last_updated: datetime = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now()

@dataclass
class CausalGraph:
    """Represents the complete causal graph"""
    relationships: List[CausalRelationship]
    variables: List[str]
    adjacency_matrix: np.ndarray
    last_updated: datetime
    stability_score: float

class CausalDAGSystem:
    """Main causal DAG discovery and management system"""
    
    def __init__(self):
        self.graph = None
        self.variable_importance = {}
        self.regime_detector = RegimeDetector()
        self.relationship_history = []
        
    def discover_causal_graph(self, data: pd.DataFrame, 
                            variables: List[str] = None) -> CausalGraph:
        """Discover causal relationships using multiple algorithms"""
        logger.info("Starting causal graph discovery")
        
        if variables is None:
            variables = [col for col in data.columns if col not in ['timestamp', 'symbol']]
        
        # Prepare data for causal discovery
        clean_data = self._prepare_data_for_causal_discovery(data, variables)
        
        # Update variables to match cleaned data columns
        actual_variables = list(clean_data.columns)
        logger.info(f"Using variables: {actual_variables}")
        
        # Run multiple causal discovery algorithms (reduced for speed)
        # Only use fastest algorithms: PC and LiNGAM
        algorithms = [
            self._run_pc_algorithm,
            self._run_lingam_algorithm
        ]
        
        all_relationships = []
        
        for algorithm in algorithms:
            try:
                relationships = algorithm(clean_data, actual_variables)
                all_relationships.extend(relationships)
                logger.info(f"Algorithm {algorithm.__name__} found {len(relationships)} relationships")
            except Exception as e:
                logger.warning(f"Algorithm {algorithm.__name__} failed: {e}")
        
        # Combine and validate relationships
        validated_relationships = self._validate_and_combine_relationships(all_relationships)
        
        # Create adjacency matrix
        adjacency_matrix = self._create_adjacency_matrix(validated_relationships, actual_variables)
        
        # Remove cycles to ensure DAG property
        validated_relationships = self._remove_cycles(validated_relationships, actual_variables)
        
        # Recreate adjacency matrix after cycle removal
        adjacency_matrix = self._create_adjacency_matrix(validated_relationships, actual_variables)
        
        # Calculate stability score
        stability_score = self._calculate_stability_score(validated_relationships)
        
        # Create causal graph
        self.graph = CausalGraph(
            relationships=validated_relationships,
            variables=actual_variables,
            adjacency_matrix=adjacency_matrix,
            last_updated=datetime.now(),
            stability_score=stability_score
        )
        
        logger.info(f"Causal graph discovery complete: {len(validated_relationships)} relationships found")
        
        return self.graph
    
    def _prepare_data_for_causal_discovery(self, data: pd.DataFrame, 
                                         variables: List[str]) -> pd.DataFrame:
        """Prepare data for causal discovery algorithms"""
        # Select only the specified variables
        clean_data = data[variables].copy()
        
        # Remove any non-numeric columns
        numeric_columns = clean_data.select_dtypes(include=[np.number]).columns
        clean_data = clean_data[numeric_columns]
        
        # Handle missing values more aggressively
        clean_data = clean_data.fillna(method='ffill').fillna(method='bfill')
        
        # Remove infinite values
        clean_data = clean_data.replace([np.inf, -np.inf], np.nan)
        clean_data = clean_data.fillna(method='ffill').fillna(method='bfill')
        
        # If still NaN values, fill with 0
        clean_data = clean_data.fillna(0)
        
        # Remove columns with zero variance
        clean_data = clean_data.loc[:, clean_data.var() > 0]
        
        # Standardize variables
        for col in clean_data.columns:
            if clean_data[col].std() > 0:
                clean_data[col] = (clean_data[col] - clean_data[col].mean()) / clean_data[col].std()
        
        # Final check - remove any remaining NaN or infinite values
        clean_data = clean_data.replace([np.inf, -np.inf], 0)
        clean_data = clean_data.fillna(0)
        
        logger.info(f"Prepared data: {clean_data.shape[0]} rows, {clean_data.shape[1]} columns")
        logger.info(f"Data columns: {list(clean_data.columns)}")
        logger.info(f"Data has NaN: {clean_data.isnull().any().any()}")
        
        return clean_data
    
    def _run_pc_algorithm(self, data: pd.DataFrame, variables: List[str]) -> List[CausalRelationship]:
        """Run PC algorithm for causal discovery (optimized)"""
        try:
            from scipy.stats import pearsonr
            from sklearn.feature_selection import mutual_info_regression
            from concurrent.futures import ThreadPoolExecutor, as_completed
            
            relationships = []
            n_vars = len(variables)
            
            # Limit to most relevant variables to speed up processing
            # Only analyze top variables if we have too many
            if n_vars > 15:
                # Calculate variance for each variable and keep top 15
                variances = {var: data[var].var() for var in variables if var in data.columns}
                top_vars = sorted(variances.items(), key=lambda x: x[1], reverse=True)[:15]
                variables = [var for var, _ in top_vars]
                n_vars = len(variables)
            
            # Parallelize correlation calculations
            def compute_correlation(i, j):
                if i >= j:  # Only compute upper triangle
                    return None
                    
                cause_var = variables[i]
                effect_var = variables[j]
                
                # Skip if variables don't exist in data
                if cause_var not in data.columns or effect_var not in data.columns:
                    return None
                
                # Check for valid data
                if data[cause_var].isnull().all() or data[effect_var].isnull().all():
                    return None
                
                # Calculate correlation
                try:
                    corr, p_value = pearsonr(data[cause_var], data[effect_var])
                    
                    # Skip if correlation calculation failed
                    if np.isnan(corr) or np.isnan(p_value):
                        return None
                    
                    # Determine if relationship is significant
                    if p_value < 0.05 and abs(corr) > 0.15:  # Higher threshold for speed
                        return CausalRelationship(
                            cause=cause_var,
                            effect=effect_var,
                            strength=abs(corr),
                            confidence=1 - p_value,
                            lag=0,
                            algorithm='PC',
                            p_value=p_value,
                            last_updated=datetime.now()
                        )
                except Exception:
                    return None
                
                return None
            
            # Use thread pool for parallel computation
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = []
                for i in range(n_vars):
                    for j in range(i + 1, n_vars):
                        futures.append(executor.submit(compute_correlation, i, j))
                
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        relationships.append(result)
            
            return relationships
        
        except Exception as e:
            logger.error(f"PC algorithm failed: {e}")
            return []
    
    def _run_ges_algorithm(self, data: pd.DataFrame, variables: List[str]) -> List[CausalRelationship]:
        """Run GES algorithm for causal discovery"""
        try:
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import r2_score
            
            relationships = []
            n_vars = len(variables)
            
            # Test all possible relationships with reduced lags for speed
            max_lag = min(2, config.causal.max_lag)  # Only test lags 1 and 2
            for lag in range(1, max_lag + 1):
                for i in range(n_vars):
                    for j in range(n_vars):
                        if i != j:
                            cause_var = variables[i]
                            effect_var = variables[j]
                            
                            # Create lagged data
                            if len(data) > lag:
                                X = data[cause_var].shift(lag).dropna()
                                y = data[effect_var].iloc[lag:]
                                
                                if len(X) > 10 and len(y) > 10:  # Minimum data points
                                    # Fit linear regression
                                    X = X.values.reshape(-1, 1)
                                    y = y.values
                                    
                                    model = LinearRegression()
                                    model.fit(X, y)
                                    
                                    # Calculate R-squared
                                    y_pred = model.predict(X)
                                    r2 = r2_score(y, y_pred)
                                    
                                    # Calculate p-value (simplified)
                                    n = len(y)
                                    p = 1  # Number of predictors
                                    f_stat = (r2 / (1 - r2)) * ((n - p - 1) / p)
                                    p_value = 1 - f_stat  # Simplified p-value calculation
                                    
                                    if r2 > config.causal.min_causal_strength and p_value < config.causal.significance_level:
                                        relationship = CausalRelationship(
                                            cause=cause_var,
                                            effect=effect_var,
                                            strength=r2,
                                            confidence=1 - p_value,
                                            lag=lag,
                                            algorithm='GES',
                                            p_value=p_value,
                                            last_updated=datetime.now()
                                        )
                                        relationships.append(relationship)
            
            return relationships
        
        except Exception as e:
            logger.error(f"GES algorithm failed: {e}")
            return []
    
    def _run_lingam_algorithm(self, data: pd.DataFrame, variables: List[str]) -> List[CausalRelationship]:
        """Run LiNGAM algorithm for causal discovery (optimized)"""
        try:
            from sklearn.linear_model import LinearRegression
            from sklearn.preprocessing import StandardScaler
            from concurrent.futures import ThreadPoolExecutor, as_completed
            
            relationships = []
            
            # Limit variables for speed if too many
            if len(variables) > 15:
                variances = {var: data[var].var() for var in variables if var in data.columns}
                top_vars = sorted(variances.items(), key=lambda x: x[1], reverse=True)[:15]
                variables = [var for var, _ in top_vars]
            
            # Standardize data
            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(data[variables])
            scaled_df = pd.DataFrame(scaled_data, columns=variables)
            
            # Simple LiNGAM implementation
            n_vars = len(variables)
            
            def compute_causal_effect(i, j):
                if i == j:
                    return None
                    
                cause_var = variables[i]
                effect_var = variables[j]
                
                # Test direct causal effect
                X = scaled_df[cause_var].values.reshape(-1, 1)
                y = scaled_df[effect_var].values
                
                model = LinearRegression()
                model.fit(X, y)
                
                # Calculate causal strength
                y_pred = model.predict(X)
                mse = np.mean((y - y_pred) ** 2)
                var_y = np.var(y)
                strength = 1 - (mse / var_y) if var_y > 0 else 0
                
                if strength > config.causal.min_causal_strength:
                    # Calculate confidence (simplified)
                    confidence = min(strength * 2, 1.0)
                    
                    return CausalRelationship(
                        cause=cause_var,
                        effect=effect_var,
                        strength=strength,
                        confidence=confidence,
                        lag=0,
                        algorithm='LiNGAM',
                        p_value=1 - confidence,
                        last_updated=datetime.now()
                    )
                return None
            
            # Parallelize causal effect calculations
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = []
                for i in range(n_vars):
                    for j in range(n_vars):
                        futures.append(executor.submit(compute_causal_effect, i, j))
                
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        relationships.append(result)
            
            return relationships
        
        except Exception as e:
            logger.error(f"LiNGAM algorithm failed: {e}")
            return []
    
    def _run_pgmpy_algorithm(self, data: pd.DataFrame, variables: List[str]) -> List[CausalRelationship]:
        """Run PGMPy-based algorithm for causal discovery"""
        try:
            from sklearn.linear_model import LinearRegression
            from sklearn.feature_selection import f_regression
            
            relationships = []
            n_vars = len(variables)
            
            # Test all possible relationships
            for i in range(n_vars):
                for j in range(n_vars):
                    if i != j:
                        cause_var = variables[i]
                        effect_var = variables[j]
                        
                        # Use F-test for feature selection
                        X = data[cause_var].values.reshape(-1, 1)
                        y = data[effect_var].values
                        
                        f_stat, p_value = f_regression(X, y)
                        
                        if p_value[0] < config.causal.significance_level:
                            # Calculate R-squared
                            model = LinearRegression()
                            model.fit(X, y)
                            y_pred = model.predict(X)
                            r2 = model.score(X, y)
                            
                            if r2 > config.causal.min_causal_strength:
                                relationship = CausalRelationship(
                                    cause=cause_var,
                                    effect=effect_var,
                                    strength=r2,
                                    confidence=1 - p_value[0],
                                    lag=0,
                                    algorithm='PGMPy',
                                    p_value=p_value[0],
                                    last_updated=datetime.now()
                                )
                                relationships.append(relationship)
            
            return relationships
        
        except Exception as e:
            logger.error(f"PGMPy algorithm failed: {e}")
            return []
    
    def _validate_and_combine_relationships(self, all_relationships: List[CausalRelationship]) -> List[CausalRelationship]:
        """Validate and combine relationships from different algorithms"""
        # Group relationships by cause-effect pair
        relationship_groups = {}
        
        for rel in all_relationships:
            key = (rel.cause, rel.effect)
            if key not in relationship_groups:
                relationship_groups[key] = []
            relationship_groups[key].append(rel)
        
        validated_relationships = []
        
        for key, relationships in relationship_groups.items():
            if len(relationships) >= 2:  # Require consensus from at least 2 algorithms
                # Calculate weighted average
                total_weight = sum(rel.confidence for rel in relationships)
                if total_weight > 0:
                    avg_strength = sum(rel.strength * rel.confidence for rel in relationships) / total_weight
                    avg_confidence = sum(rel.confidence for rel in relationships) / len(relationships)
                    avg_lag = int(sum(rel.lag for rel in relationships) / len(relationships))
                    avg_p_value = sum(rel.p_value for rel in relationships) / len(relationships)
                    
                    # Use the most recent timestamp
                    latest_update = max(rel.last_updated for rel in relationships)
                    
                    # Get algorithm names
                    algorithms = [rel.algorithm for rel in relationships]
                    
                    validated_rel = CausalRelationship(
                        cause=key[0],
                        effect=key[1],
                        strength=avg_strength,
                        confidence=avg_confidence,
                        lag=avg_lag,
                        algorithm=f"Consensus({','.join(set(algorithms))})",
                        p_value=avg_p_value,
                        last_updated=latest_update
                    )
                    
                    validated_relationships.append(validated_rel)
        
        return validated_relationships
    
    def _create_adjacency_matrix(self, relationships: List[CausalRelationship], 
                               variables: List[str]) -> np.ndarray:
        """Create adjacency matrix from relationships"""
        n_vars = len(variables)
        adj_matrix = np.zeros((n_vars, n_vars))
        
        var_to_idx = {var: i for i, var in enumerate(variables)}
        
        for rel in relationships:
            if rel.cause in var_to_idx and rel.effect in var_to_idx:
                i = var_to_idx[rel.cause]
                j = var_to_idx[rel.effect]
                adj_matrix[i, j] = rel.strength * rel.confidence
        
        return adj_matrix
    
    def _calculate_stability_score(self, relationships: List[CausalRelationship]) -> float:
        """Calculate stability score for the causal graph"""
        if not relationships:
            return 0.0
        
        # Calculate average confidence
        avg_confidence = sum(rel.confidence for rel in relationships) / len(relationships)
        
        # Calculate consistency (how many algorithms agree)
        algorithm_counts = {}
        for rel in relationships:
            alg = rel.algorithm
            if alg.startswith('Consensus'):
                # Extract number of algorithms from consensus
                alg_count = len(alg.split('(')[1].split(')')[0].split(','))
            else:
                alg_count = 1
            
            key = (rel.cause, rel.effect)
            if key not in algorithm_counts:
                algorithm_counts[key] = []
            algorithm_counts[key].append(alg_count)
        
        # Calculate consistency score
        consistency_scores = []
        for key, counts in algorithm_counts.items():
            max_count = max(counts)
            consistency_scores.append(max_count / 4.0)  # Normalize by max possible algorithms
        
        avg_consistency = sum(consistency_scores) / len(consistency_scores) if consistency_scores else 0.0
        
        # Combine confidence and consistency
        stability_score = (avg_confidence + avg_consistency) / 2.0
        
        return min(stability_score, 1.0)
    
    def update_causal_graph(self, new_data: pd.DataFrame) -> CausalGraph:
        """Update causal graph with new data"""
        logger.info("Updating causal graph with new data")
        
        if self.graph is None:
            return self.discover_causal_graph(new_data)
        
        # Detect regime change
        regime_changed = self.regime_detector.detect_regime_change(new_data)
        
        if regime_changed:
            logger.info("Regime change detected, rebuilding causal graph")
            return self.discover_causal_graph(new_data)
        
        # Update existing relationships
        updated_relationships = []
        
        for rel in self.graph.relationships:
            # Recalculate relationship strength with new data
            updated_rel = self._update_relationship_strength(rel, new_data)
            updated_relationships.append(updated_rel)
        
        # Check for new relationships
        new_relationships = self._discover_new_relationships(new_data)
        updated_relationships.extend(new_relationships)
        
        # Update adjacency matrix
        adjacency_matrix = self._create_adjacency_matrix(updated_relationships, self.graph.variables)
        
        # Calculate new stability score
        stability_score = self._calculate_stability_score(updated_relationships)
        
        # Create updated graph
        self.graph = CausalGraph(
            relationships=updated_relationships,
            variables=self.graph.variables,
            adjacency_matrix=adjacency_matrix,
            last_updated=datetime.now(),
            stability_score=stability_score
        )
        
        # Store relationship history
        self.relationship_history.append({
            'timestamp': datetime.now(),
            'relationships': updated_relationships.copy(),
            'stability_score': stability_score
        })
        
        logger.info(f"Causal graph updated: {len(updated_relationships)} relationships")
        
        return self.graph
    
    def _update_relationship_strength(self, relationship: CausalRelationship, 
                                    new_data: pd.DataFrame) -> CausalRelationship:
        """Update relationship strength with new data"""
        try:
            # Recalculate strength using new data
            if relationship.cause in new_data.columns and relationship.effect in new_data.columns:
                from scipy.stats import pearsonr
                
                # Use recent data (last 30 days or available data)
                recent_data = new_data.tail(30)
                
                if len(recent_data) > 5:
                    corr, p_value = pearsonr(
                        recent_data[relationship.cause], 
                        recent_data[relationship.effect]
                    )
                    
                    # Update strength and confidence
                    new_strength = abs(corr)
                    new_confidence = 1 - p_value
                    
                    # Weighted average with previous values
                    alpha = 0.3  # Learning rate
                    updated_strength = alpha * new_strength + (1 - alpha) * relationship.strength
                    updated_confidence = alpha * new_confidence + (1 - alpha) * relationship.confidence
                    
                    relationship.strength = updated_strength
                    relationship.confidence = updated_confidence
                    relationship.p_value = p_value
                    relationship.last_updated = datetime.now()
            
            return relationship
        
        except Exception as e:
            logger.warning(f"Failed to update relationship {relationship.cause} -> {relationship.effect}: {e}")
            return relationship
    
    def _discover_new_relationships(self, new_data: pd.DataFrame) -> List[CausalRelationship]:
        """Discover new relationships in the updated data"""
        # Use a subset of algorithms for efficiency
        algorithms = [self._run_pc_algorithm]
        
        new_relationships = []
        
        for algorithm in algorithms:
            try:
                relationships = algorithm(new_data, self.graph.variables)
                new_relationships.extend(relationships)
            except Exception as e:
                logger.warning(f"New relationship discovery failed: {e}")
        
        return new_relationships
    
    def get_causal_features(self, target_variable: str) -> List[str]:
        """Get causal features that influence the target variable"""
        if self.graph is None:
            return []
        
        causal_features = []
        
        for rel in self.graph.relationships:
            if rel.effect == target_variable and rel.strength > config.causal.min_causal_strength:
                causal_features.append(rel.cause)
        
        # Sort by causal strength
        causal_features.sort(key=lambda x: self._get_causal_strength(x, target_variable), reverse=True)
        
        return causal_features
    
    def _get_causal_strength(self, cause: str, effect: str) -> float:
        """Get causal strength between two variables"""
        for rel in self.graph.relationships:
            if rel.cause == cause and rel.effect == effect:
                return rel.strength * rel.confidence
        return 0.0
    
    def visualize_causal_graph(self, save_path: str = None) -> None:
        """Visualize the causal graph"""
        if self.graph is None:
            logger.warning("No causal graph to visualize")
            return
        
        # Create NetworkX graph
        G = nx.DiGraph()
        
        # Add nodes
        for var in self.graph.variables:
            G.add_node(var)
        
        # Add edges
        for rel in self.graph.relationships:
            if rel.strength > config.causal.min_causal_strength:
                G.add_edge(rel.cause, rel.effect, 
                          weight=rel.strength, 
                          confidence=rel.confidence)
        
        # Create visualization
        plt.figure(figsize=(15, 12))
        pos = nx.spring_layout(G, k=3, iterations=50)
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, 
                              node_color='lightblue', 
                              node_size=1000,
                              alpha=0.7)
        
        # Draw edges with thickness based on strength
        edges = G.edges()
        weights = [G[u][v]['weight'] for u, v in edges]
        
        nx.draw_networkx_edges(G, pos, 
                              width=[w * 5 for w in weights],
                              alpha=0.6,
                              edge_color='gray',
                              arrows=True,
                              arrowsize=20)
        
        # Draw labels
        nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold')
        
        # Add edge labels for strength
        edge_labels = {}
        for u, v in edges:
            strength = G[u][v]['weight']
            confidence = G[u][v]['confidence']
            edge_labels[(u, v)] = f"{strength:.2f}\n({confidence:.2f})"
        
        nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=6)
        
        plt.title(f"Causal DAG (Stability: {self.graph.stability_score:.2f})")
        plt.axis('off')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
    
    def get_graph_summary(self) -> Dict[str, Any]:
        """Get summary statistics of the causal graph"""
        if self.graph is None:
            return {}
        
        summary = {
            'total_relationships': len(self.graph.relationships),
            'total_variables': len(self.graph.variables),
            'stability_score': self.graph.stability_score,
            'last_updated': self.graph.last_updated,
            'strong_relationships': len([r for r in self.graph.relationships 
                                       if r.strength > 0.5]),
            'high_confidence_relationships': len([r for r in self.graph.relationships 
                                                if r.confidence > 0.8]),
            'average_strength': np.mean([r.strength for r in self.graph.relationships]),
            'average_confidence': np.mean([r.confidence for r in self.graph.relationships])
        }
        
        return summary
    
    def _run_causalml_algorithm(self, data: pd.DataFrame, variables: List[str]) -> List[CausalRelationship]:
        """Run CausalML-based causal discovery"""
        relationships = []
        
        if not CAUSALML_AVAILABLE:
            return relationships
        
        try:
            # Use CausalML for causal effect estimation
            # This is a simplified implementation - in practice, you'd need treatment/control groups
            
            # For demonstration, we'll use correlation-based relationships
            # In a real implementation, you'd use CausalML's treatment effect estimation
            
            numeric_columns = [col for col in variables if col in data.columns and data[col].dtype in ['float64', 'int64']]
            
            for i, cause in enumerate(numeric_columns):
                for j, effect in enumerate(numeric_columns):
                    if i != j:  # Don't correlate with self
                        # Calculate correlation as proxy for causal strength
                        corr = data[cause].corr(data[effect])
                        
                        if not pd.isna(corr) and abs(corr) > 0.3:  # Threshold for significance
                            # Use CausalML's propensity score as confidence measure
                            try:
                                # Simplified propensity score calculation
                                propensity_model = ElasticNetPropensityModel()
                                # This would normally use treatment/control data
                                confidence = min(abs(corr) * 1.2, 0.95)  # Boost confidence for CausalML
                            except:
                                confidence = abs(corr)
                            
                            relationships.append(CausalRelationship(
                                cause=cause,
                                effect=effect,
                                strength=abs(corr),
                                confidence=confidence,
                                algorithm='causalml',
                                p_value=1 - abs(corr)  # Simplified p-value
                            ))
        
        except Exception as e:
            logger.warning(f"CausalML algorithm failed: {e}")
        
        return relationships
    
    def _remove_cycles(self, relationships: List[CausalRelationship], variables: List[str]) -> List[CausalRelationship]:
        """Remove cycles from causal relationships to ensure DAG property"""
        try:
            # Create directed graph
            G = nx.DiGraph()
            G.add_nodes_from(variables)
            
            # Add edges with weights (strength)
            for rel in relationships:
                G.add_edge(rel.cause, rel.effect, weight=rel.strength)
            
            # Remove cycles by removing weakest edges
            while not nx.is_directed_acyclic_graph(G):
                # Find cycles
                cycles = list(nx.simple_cycles(G))
                if not cycles:
                    break
                
                # Find the weakest edge in the first cycle
                cycle = cycles[0]
                weakest_edge = None
                weakest_weight = float('inf')
                
                for i in range(len(cycle)):
                    source = cycle[i]
                    target = cycle[(i + 1) % len(cycle)]
                    if G.has_edge(source, target):
                        weight = G[source][target]['weight']
                        if weight < weakest_weight:
                            weakest_weight = weight
                            weakest_edge = (source, target)
                
                # Remove weakest edge
                if weakest_edge:
                    G.remove_edge(weakest_edge[0], weakest_edge[1])
                    logger.info(f"Removed cycle edge: {weakest_edge[0]} -> {weakest_edge[1]} (weight: {weakest_weight:.3f})")
            
            # Recreate relationships list from acyclic graph
            acyclic_relationships = []
            for rel in relationships:
                if G.has_edge(rel.cause, rel.effect):
                    acyclic_relationships.append(rel)
            
            logger.info(f"Cycle removal complete: {len(relationships)} -> {len(acyclic_relationships)} relationships")
            return acyclic_relationships
            
        except Exception as e:
            logger.warning(f"Cycle removal failed: {e}")
            return relationships

class RegimeDetector:
    """Detects market regime changes for causal graph updates"""
    
    def __init__(self):
        self.regime_threshold = 0.3
        self.lookback_period = 30
    
    def detect_regime_change(self, new_data: pd.DataFrame) -> bool:
        """Detect if market regime has changed"""
        try:
            if len(new_data) < self.lookback_period:
                return False
            
            # Calculate volatility regime
            recent_vol = new_data['close'].pct_change().std()
            historical_vol = new_data['close'].pct_change().rolling(30).std().mean()
            
            vol_change = abs(recent_vol - historical_vol) / historical_vol
            
            # Calculate trend regime
            recent_trend = new_data['close'].pct_change().mean()
            historical_trend = new_data['close'].pct_change().rolling(30).mean().mean()
            
            trend_change = abs(recent_trend - historical_trend)
            
            # Regime change if either volatility or trend changes significantly
            regime_changed = (vol_change > self.regime_threshold or 
                            trend_change > self.regime_threshold)
            
            return regime_changed
        
        except Exception as e:
            logger.warning(f"Regime detection failed: {e}")
            return False

# Example usage
if __name__ == "__main__":
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    
    data = pd.DataFrame({
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='H'),
        'btc_price': np.cumsum(np.random.randn(n_samples) * 0.01) + 50000,
        'fed_rate': np.random.normal(0.05, 0.01, n_samples),
        'vix': np.random.exponential(20, n_samples),
        'dxy': np.random.normal(100, 5, n_samples),
        'volume': np.random.exponential(1000000, n_samples),
        'sentiment': np.random.normal(0, 0.1, n_samples)
    })
    
    # Initialize causal DAG system
    causal_system = CausalDAGSystem()
    
    # Discover causal graph
    graph = causal_system.discover_causal_graph(data)
    
    # Print summary
    summary = causal_system.get_graph_summary()
    print("Causal Graph Summary:")
    for key, value in summary.items():
        print(f"{key}: {value}")
    
    # Visualize graph
    causal_system.visualize_causal_graph('causal_graph.png')
