"""
Visualization Module for Trading System
Generates comprehensive charts and graphs for analysis and decisions
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import logging
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime
import os

# Set style
sns.set_style("darkgrid")
plt.rcParams['figure.figsize'] = (12, 6)

class TradingVisualizationEngine:
    """Comprehensive visualization engine for trading system"""
    
    def __init__(self, output_dir: str = "visualizations"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    def visualize_portfolio_allocation(self, 
                                      portfolio_weights: Dict[str, float],
                                      asset_explanations: Dict,
                                      asset_type: str = "crypto") -> str:
        """Create portfolio allocation visualizations"""
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Portfolio Allocation', 'Allocation by Risk Level',
                          'Confidence Scores', 'Risk-Return Profile'),
            specs=[[{'type': 'pie'}, {'type': 'bar'}],
                   [{'type': 'bar'}, {'type': 'scatter'}]]
        )
        
        # 1. Pie chart - Portfolio allocation
        assets = list(portfolio_weights.keys())
        weights = list(portfolio_weights.values())
        
        fig.add_trace(
            go.Pie(labels=assets, values=weights, 
                   textinfo='label+percent',
                   hovertemplate='%{label}<br>Weight: %{percent}<br>Value: %{value:.1%}<extra></extra>'),
            row=1, col=1
        )
        
        # 2. Bar chart - Risk levels
        risk_data = {}
        for asset, exp in asset_explanations.items():
            risk_level = exp['risk_level']['level']
            risk_data[asset] = risk_level
        
        risk_colors = {'low': 'green', 'medium': 'orange', 'high': 'red'}
        colors = [risk_colors.get(risk_data[a], 'gray') for a in assets]
        
        fig.add_trace(
            go.Bar(x=assets, y=weights, marker_color=colors,
                   name='Allocation by Risk',
                   hovertemplate='%{x}<br>Weight: %{y:.1%}<br>Risk: ' + 
                                str([risk_data[a] for a in assets]) + '<extra></extra>'),
            row=1, col=2
        )
        
        # 3. Bar chart - Confidence scores
        confidences = [asset_explanations[a]['confidence'] for a in assets]
        
        fig.add_trace(
            go.Bar(x=assets, y=confidences,
                   marker_color='lightblue',
                   name='Confidence Score',
                   hovertemplate='%{x}<br>Confidence: %{y:.1f}%<extra></extra>'),
            row=2, col=1
        )
        
        # 4. Scatter - Risk-Return (if available)
        # For now, use weights and confidence as proxy
        fig.add_trace(
            go.Scatter(x=confidences, y=weights,
                      mode='markers+text',
                      text=assets,
                      textposition="top center",
                      marker=dict(size=15, color=weights, 
                                colorscale='Viridis', showscale=True),
                      name='Assets',
                      hovertemplate='%{text}<br>Confidence: %{x:.1f}%<br>Weight: %{y:.1%}<extra></extra>'),
            row=2, col=2
        )
        
        fig.update_layout(
            title_text=f"{asset_type.capitalize()} Portfolio Allocation Analysis",
            showlegend=False,
            height=800,
            width=1200
        )
        
        output_file = os.path.join(self.output_dir, f'{asset_type}_portfolio_allocation.html')
        fig.write_html(output_file)
        logging.info(f"Portfolio allocation visualization saved to {output_file}")
        
        return output_file
    
    def visualize_trading_signals(self,
                                  signals: Dict[str, pd.DataFrame],
                                  price_data: Dict[str, pd.DataFrame],
                                  asset_type: str = "crypto") -> str:
        """Visualize trading signals over time"""
        
        num_assets = len(signals)
        rows = min(num_assets, 4)
        
        fig = make_subplots(
            rows=rows, cols=1,
            subplot_titles=[f"{asset} - Signals & Price" for asset in list(signals.keys())[:rows]],
            specs=[[{"secondary_y": True}] for _ in range(rows)],
            vertical_spacing=0.1
        )
        
        for idx, (asset, signal_df) in enumerate(list(signals.items())[:rows], 1):
            if signal_df.empty:
                continue
                
            # Get price data
            if asset in price_data and 'Close' in price_data[asset].columns:
                prices = price_data[asset]['Close']
                
                # Align indices
                common_idx = signal_df.index.intersection(prices.index)
                if len(common_idx) > 0:
                    signals_aligned = signal_df.loc[common_idx]
                    prices_aligned = prices.loc[common_idx]
                    
                    # Plot price
                    fig.add_trace(
                        go.Scatter(x=common_idx, y=prices_aligned,
                                  name=f'{asset} Price',
                                  line=dict(color='blue', width=2),
                                  hovertemplate='Date: %{x}<br>Price: $%{y:.2f}<extra></extra>'),
                        row=idx, col=1, secondary_y=False
                    )
                    
                    # Plot signal
                    if 'final_signal' in signals_aligned.columns:
                        fig.add_trace(
                            go.Scatter(x=common_idx, y=signals_aligned['final_signal'],
                                      name=f'{asset} Signal',
                                      line=dict(color='red', width=2, dash='dash'),
                                      hovertemplate='Date: %{x}<br>Signal: %{y:.2f}<extra></extra>'),
                            row=idx, col=1, secondary_y=True
                        )
                        
                        # Add buy/sell markers
                        buy_signals = signals_aligned[signals_aligned['final_signal'] > 0.5]
                        sell_signals = signals_aligned[signals_aligned['final_signal'] < -0.5]
                        
                        if not buy_signals.empty:
                            buy_prices = prices_aligned.loc[buy_signals.index]
                            fig.add_trace(
                                go.Scatter(x=buy_signals.index, y=buy_prices,
                                          mode='markers',
                                          name='Buy Signal',
                                          marker=dict(symbol='triangle-up', size=15, color='green'),
                                          hovertemplate='BUY<br>Date: %{x}<br>Price: $%{y:.2f}<extra></extra>'),
                                row=idx, col=1, secondary_y=False
                            )
                        
                        if not sell_signals.empty:
                            sell_prices = prices_aligned.loc[sell_signals.index]
                            fig.add_trace(
                                go.Scatter(x=sell_signals.index, y=sell_prices,
                                          mode='markers',
                                          name='Sell Signal',
                                          marker=dict(symbol='triangle-down', size=15, color='red'),
                                          hovertemplate='SELL<br>Date: %{x}<br>Price: $%{y:.2f}<extra></extra>'),
                                row=idx, col=1, secondary_y=False
                            )
            
            # Update y-axes
            fig.update_yaxes(title_text="Price ($)", row=idx, col=1, secondary_y=False)
            fig.update_yaxes(title_text="Signal", row=idx, col=1, secondary_y=True)
        
        fig.update_layout(
            title_text=f"{asset_type.capitalize()} Trading Signals Over Time",
            height=300 * rows,
            width=1200,
            showlegend=True
        )
        
        output_file = os.path.join(self.output_dir, f'{asset_type}_trading_signals.html')
        fig.write_html(output_file)
        logging.info(f"Trading signals visualization saved to {output_file}")
        
        return output_file
    
    def visualize_causal_relationships(self, 
                                      causal_explanations: List[Dict],
                                      top_n: int = 15) -> str:
        """Visualize top causal relationships"""
        
        if not causal_explanations:
            logging.warning("No causal relationships to visualize")
            return None
        
        # Prepare data
        top_effects = causal_explanations[:top_n]
        
        labels = [f"{r['asset']}: {r['treatment']} → {r['outcome']}" for r in top_effects]
        effects = [r['effect'] * 100 for r in top_effects]  # Convert to percentage
        colors = ['green' if e > 0 else 'red' for e in effects]
        
        # Create figure
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            y=labels,
            x=effects,
            orientation='h',
            marker_color=colors,
            text=[f"{e:+.2f}%" for e in effects],
            textposition='outside',
            hovertemplate='%{y}<br>Effect: %{x:.2f}%<extra></extra>'
        ))
        
        fig.update_layout(
            title='Top Causal Relationships Discovered',
            xaxis_title='Causal Effect (%)',
            yaxis_title='Relationship',
            height=600,
            width=1000,
            showlegend=False
        )
        
        # Add vertical line at zero
        fig.add_vline(x=0, line_dash="dash", line_color="gray")
        
        output_file = os.path.join(self.output_dir, 'causal_relationships.html')
        fig.write_html(output_file)
        logging.info(f"Causal relationships visualization saved to {output_file}")
        
        return output_file
    
    def visualize_backtest_performance(self,
                                      backtest_results: Dict,
                                      benchmark_results: Dict = None) -> str:
        """Visualize backtesting performance metrics"""
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Portfolio Value Over Time', 'Drawdown Analysis',
                          'Monthly Returns Distribution', 'Performance Metrics'),
            specs=[[{'type': 'scatter'}, {'type': 'scatter'}],
                   [{'type': 'histogram'}, {'type': 'bar'}]]
        )
        
        # 1. Portfolio value over time
        if 'portfolio_value' in backtest_results:
            portfolio_value = backtest_results['portfolio_value']
            
            fig.add_trace(
                go.Scatter(x=portfolio_value.index, y=portfolio_value,
                          name='Portfolio Value',
                          line=dict(color='blue', width=2),
                          fill='tonexty',
                          hovertemplate='Date: %{x}<br>Value: $%{y:,.2f}<extra></extra>'),
                row=1, col=1
            )
            
            if benchmark_results and 'portfolio_value' in benchmark_results:
                benchmark_value = benchmark_results['portfolio_value']
                fig.add_trace(
                    go.Scatter(x=benchmark_value.index, y=benchmark_value,
                              name='Benchmark',
                              line=dict(color='gray', width=2, dash='dash'),
                              hovertemplate='Date: %{x}<br>Value: $%{y:,.2f}<extra></extra>'),
                    row=1, col=1
                )
        
        # 2. Drawdown
        if 'drawdown' in backtest_results:
            drawdown = backtest_results['drawdown'] * 100  # Convert to percentage
            
            fig.add_trace(
                go.Scatter(x=drawdown.index, y=drawdown,
                          name='Drawdown',
                          fill='tozeroy',
                          line=dict(color='red', width=1),
                          hovertemplate='Date: %{x}<br>Drawdown: %{y:.2f}%<extra></extra>'),
                row=1, col=2
            )
        
        # 3. Returns distribution
        if 'returns' in backtest_results:
            returns = backtest_results['returns'] * 100
            
            fig.add_trace(
                go.Histogram(x=returns, name='Returns',
                            marker_color='lightblue',
                            nbinsx=50,
                            hovertemplate='Return: %{x:.2f}%<br>Count: %{y}<extra></extra>'),
                row=2, col=1
            )
        
        # 4. Performance metrics
        if 'metrics' in backtest_results:
            metrics = backtest_results['metrics']
            metric_names = list(metrics.keys())
            metric_values = list(metrics.values())
            
            fig.add_trace(
                go.Bar(x=metric_names, y=metric_values,
                      marker_color='green',
                      text=[f"{v:.2f}" for v in metric_values],
                      textposition='outside',
                      hovertemplate='%{x}<br>Value: %{y:.2f}<extra></extra>'),
                row=2, col=2
            )
        
        fig.update_layout(
            title_text='Backtesting Performance Analysis',
            showlegend=True,
            height=900,
            width=1400
        )
        
        fig.update_xaxes(title_text="Date", row=1, col=1)
        fig.update_yaxes(title_text="Portfolio Value ($)", row=1, col=1)
        fig.update_xaxes(title_text="Date", row=1, col=2)
        fig.update_yaxes(title_text="Drawdown (%)", row=1, col=2)
        fig.update_xaxes(title_text="Return (%)", row=2, col=1)
        fig.update_yaxes(title_text="Frequency", row=2, col=1)
        fig.update_xaxes(title_text="Metric", row=2, col=2)
        fig.update_yaxes(title_text="Value", row=2, col=2)
        
        output_file = os.path.join(self.output_dir, 'backtest_performance.html')
        fig.write_html(output_file)
        logging.info(f"Backtest performance visualization saved to {output_file}")
        
        return output_file
    
    def create_decision_dashboard(self,
                                 portfolio_weights: Dict[str, float],
                                 asset_explanations: Dict,
                                 signals: Dict[str, pd.DataFrame],
                                 causal_explanations: List[Dict],
                                 backtest_results: Dict = None) -> str:
        """Create comprehensive decision dashboard"""
        
        # This creates a master dashboard combining multiple visualizations
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=('Portfolio Allocation', 'Top Causal Effects',
                          'Signal Strength by Asset', 'Risk Distribution',
                          'Confidence Scores', 'Performance Summary'),
            specs=[[{'type': 'pie'}, {'type': 'bar'}],
                   [{'type': 'bar'}, {'type': 'pie'}],
                   [{'type': 'bar'}, {'type': 'table'}]],
            vertical_spacing=0.12,
            horizontal_spacing=0.15
        )
        
        assets = list(portfolio_weights.keys())
        weights = list(portfolio_weights.values())
        
        # 1. Portfolio allocation pie
        fig.add_trace(
            go.Pie(labels=assets, values=weights,
                   textinfo='label+percent',
                   hole=0.3),
            row=1, col=1
        )
        
        # 2. Top causal effects bar
        if causal_explanations:
            top_5 = causal_explanations[:5]
            causal_labels = [f"{r['treatment'][:15]}" for r in top_5]
            causal_effects = [r['effect'] * 100 for r in top_5]
            causal_colors = ['green' if e > 0 else 'red' for e in causal_effects]
            
            fig.add_trace(
                go.Bar(x=causal_labels, y=causal_effects,
                      marker_color=causal_colors,
                      text=[f"{e:+.1f}%" for e in causal_effects],
                      textposition='outside'),
                row=1, col=2
            )
        
        # 3. Signal strength
        signal_strengths = {}
        for asset, signal_df in signals.items():
            if not signal_df.empty and 'final_signal' in signal_df.columns:
                signal_strengths[asset] = signal_df['final_signal'].iloc[-1]
        
        if signal_strengths:
            sig_assets = list(signal_strengths.keys())
            sig_values = list(signal_strengths.values())
            sig_colors = ['green' if s > 0 else 'red' for s in sig_values]
            
            fig.add_trace(
                go.Bar(x=sig_assets, y=sig_values,
                      marker_color=sig_colors,
                      text=[f"{s:.2f}" for s in sig_values],
                      textposition='outside'),
                row=2, col=1
            )
        
        # 4. Risk distribution pie
        risk_distribution = {'low': 0, 'medium': 0, 'high': 0}
        for exp in asset_explanations.values():
            risk_level = exp['risk_level']['level']
            risk_distribution[risk_level] += exp['weight']
        
        fig.add_trace(
            go.Pie(labels=list(risk_distribution.keys()),
                   values=list(risk_distribution.values()),
                   marker_colors=['green', 'orange', 'red']),
            row=2, col=2
        )
        
        # 5. Confidence scores
        confidences = [asset_explanations[a]['confidence'] for a in assets]
        
        fig.add_trace(
            go.Bar(x=assets, y=confidences,
                   marker_color='lightblue',
                   text=[f"{c:.0f}%" for c in confidences],
                   textposition='outside'),
            row=3, col=1
        )
        
        # 6. Performance summary table
        if backtest_results and 'metrics' in backtest_results:
            metrics = backtest_results['metrics']
            
            table_data = [
                ['Metric', 'Value'],
                *[[k, f"{v:.2f}"] for k, v in list(metrics.items())[:6]]
            ]
            
            fig.add_trace(
                go.Table(
                    header=dict(values=['<b>Metric</b>', '<b>Value</b>'],
                              fill_color='paleturquoise',
                              align='left'),
                    cells=dict(values=list(zip(*table_data)),
                             fill_color='lavender',
                             align='left')),
                row=3, col=2
            )
        
        fig.update_layout(
            title_text='Trading Decision Dashboard',
            showlegend=False,
            height=1200,
            width=1400
        )
        
        output_file = os.path.join(self.output_dir, 'decision_dashboard.html')
        fig.write_html(output_file)
        logging.info(f"Decision dashboard saved to {output_file}")
        
        return output_file
    
    def plot_correlation_matrix(self, returns_data: pd.DataFrame, 
                               asset_type: str = "crypto") -> str:
        """Create correlation matrix heatmap"""
        
        if returns_data.empty:
            logging.warning("No returns data for correlation matrix")
            return None
        
        corr_matrix = returns_data.corr()
        
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.values,
            texttemplate='%{text:.2f}',
            textfont={"size": 10},
            colorbar=dict(title="Correlation")
        ))
        
        fig.update_layout(
            title=f'{asset_type.capitalize()} Asset Correlation Matrix',
            xaxis_title='Assets',
            yaxis_title='Assets',
            height=700,
            width=700
        )
        
        output_file = os.path.join(self.output_dir, f'{asset_type}_correlation_matrix.html')
        fig.write_html(output_file)
        logging.info(f"Correlation matrix saved to {output_file}")
        
        return output_file
    
    def generate_all_visualizations(self,
                                   portfolio_weights: Dict[str, float],
                                   asset_explanations: Dict,
                                   signals: Dict[str, pd.DataFrame],
                                   price_data: Dict[str, pd.DataFrame],
                                   causal_explanations: List[Dict],
                                   returns_data: pd.DataFrame,
                                   backtest_results: Dict = None,
                                   asset_type: str = "crypto") -> List[str]:
        """Generate all visualizations at once"""
        
        output_files = []
        
        try:
            # 1. Portfolio allocation
            file1 = self.visualize_portfolio_allocation(
                portfolio_weights, asset_explanations, asset_type
            )
            if file1:
                output_files.append(file1)
            
            # 2. Trading signals
            file2 = self.visualize_trading_signals(signals, price_data, asset_type)
            if file2:
                output_files.append(file2)
            
            # 3. Causal relationships
            file3 = self.visualize_causal_relationships(causal_explanations)
            if file3:
                output_files.append(file3)
            
            # 4. Backtest performance
            if backtest_results:
                file4 = self.visualize_backtest_performance(backtest_results)
                if file4:
                    output_files.append(file4)
            
            # 5. Correlation matrix
            file5 = self.plot_correlation_matrix(returns_data, asset_type)
            if file5:
                output_files.append(file5)
            
            # 6. Decision dashboard
            file6 = self.create_decision_dashboard(
                portfolio_weights, asset_explanations, signals,
                causal_explanations, backtest_results
            )
            if file6:
                output_files.append(file6)
            
            logging.info(f"Generated {len(output_files)} visualizations")
            
        except Exception as e:
            logging.error(f"Error generating visualizations: {e}")
        
        return output_files

