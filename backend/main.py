from fastapi import FastAPI
from pydantic import BaseModel
import yfinance as yf
import numpy as np
import pandas as pd
from qiskit.utils import algorithm_globals
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.algorithms import MinimumEigenOptimizer
from qiskit.primitives import Sampler
from qiskit_algorithms import QAOA
from qiskit.algorithms.optimizers import COBYLA

app = FastAPI()

# Request model (what frontend will send)
class PortfolioRequest(BaseModel):
    stocks: list[str]
    start_date: str
    end_date: str
    k: int

@app.post("/optimize")
def optimize_portfolio(req: PortfolioRequest):
    try:
        # -----------------------------
        # Step 1: Load Stock Data
        # -----------------------------
        data = yf.download(req.stocks, start=req.start_date, end=req.end_date, auto_adjust=True)['Close']
        returns = data.pct_change().dropna()
        mean_returns = returns.mean()
        cov_matrix = returns.cov()

        # -----------------------------
        # Step 2: QUBO Problem
        # -----------------------------
        qp = QuadraticProgram()
        num_assets = len(req.stocks)

        for i in range(num_assets):
            qp.binary_var(name=f"x{i}")

        risk_aversion = 0.5
        linear = -mean_returns.values
        quadratic = cov_matrix.values * risk_aversion
        qp.minimize(linear=linear, quadratic=quadratic)

        # Budget: choose exactly k assets
        qp.linear_constraint(
            linear={f"x{i}": 1 for i in range(num_assets)},
            sense="==",
            rhs=req.k,
            name="budget"
        )

        # -----------------------------
        # Step 3: Solve with QAOA
        # -----------------------------
        algorithm_globals.random_seed = 42
        sampler = Sampler()
        qaoa = QAOA(sampler=sampler, optimizer=COBYLA(maxiter=100), reps=2)
        optimizer = MinimumEigenOptimizer(qaoa)
        result = optimizer.solve(qp)

        # -----------------------------
        # Step 4: Format Output
        # -----------------------------
        selected_indices = [i for i, val in enumerate(result.x) if val == 1]
        selected_stocks = [req.stocks[i] for i in selected_indices]

        return {
            "selected_stocks": selected_stocks,
            "binary_solution": result.x.tolist(),
            "objective_value": result.fval
        }

    except Exception as e:
        return {"error": str(e)}
