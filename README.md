# Automated Trade Reconciliation Engine

## Overview
A middle-office operational script designed to automate the End-of-Day (EOD) reconciliation process between Front Office execution logs and Clearing Broker settlement datasets. 

## System Architecture & Financial Logic
The engine executes an outer merge on `Trade_ID`, `Symbol`, and `Side` to flag:
* Unmatched Trades: Risk of unhedged exposure or phantom executions.
* Price Discrepancies: Utilizes `numpy.isclose()` to handle floating-point precision errors.
* Volume Mismatches: Flags sizing errors impacting margin calculations.

## Tech Stack
* Language: Python 3.14.3
* Data Processing: `pandas`, `numpy`
* Paradigm: Vectorized tabular data manipulation for O(N) time complexity matching.