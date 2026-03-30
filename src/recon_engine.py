import pandas as pd
import numpy as np
import logging
import os
from datetime import datetime

# Configure Professional Logging
os.makedirs('../logs', exist_ok=True)
log_filename = datetime.now().strftime("../logs/recon_execution_%Y%m%d.log")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)

def run_reconciliation(fo_path, broker_path, output_path):
    logging.info("Initializing Automated Trade Reconciliation Engine...")
    
    if not os.path.exists(fo_path) or not os.path.exists(broker_path):
        logging.critical("Data files missing. Halting execution.")
        return

    try:
        fo_df = pd.read_csv(fo_path)
        broker_df = pd.read_csv(broker_path)
        logging.info(f"Ingested {len(fo_df)} Front Office records and {len(broker_df)} Broker records.")
    except Exception as e:
        logging.error(f"Failed to read CSV files: {e}")
        return

    fo_df.columns = [col.strip().upper() for col in fo_df.columns]
    broker_df.columns = [col.strip().upper() for col in broker_df.columns]

    logging.info("Executing O(N) outer merge on Trade_ID, Symbol, and Side...")
    recon_df = pd.merge(fo_df, broker_df, on=['TRADE_ID', 'SYMBOL', 'SIDE'], 
                        how='outer', suffixes=('_FO', '_BROKER'), indicator=True)

    discrepancies = []
    for index, row in recon_df.iterrows():
        status = []
        if row['_merge'] == 'left_only':
            status.append("MISSING_IN_BROKER")
        elif row['_merge'] == 'right_only':
            status.append("MISSING_IN_FO")
        else:
            if row['VOLUME_FO'] != row['VOLUME_BROKER']:
                status.append(f"VOL_MISMATCH")
            if not np.isclose(row['PRICE_FO'], row['PRICE_BROKER'], atol=0.01):
                status.append(f"PRICE_MISMATCH")
        
        if not status:
            status.append("MATCHED")
            
        discrepancies.append(" ; ".join(status))

    recon_df['RECON_STATUS'] = discrepancies
    recon_df.drop(columns=['_merge'], inplace=True)
    
    exceptions_df = recon_df[recon_df['RECON_STATUS'] != "MATCHED"]
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    exceptions_df.to_csv(output_path, index=False)
    
    logging.info(f"Reconciliation complete. {len(exceptions_df)} critical exceptions isolated.")
    logging.info(f"Report exported to: {output_path}")

if __name__ == "__main__":
    FRONT_OFFICE_FILE = '../data/front_office.csv'
    BROKER_FILE = '../data/clearing_broker.csv'
    OUTPUT_FILE = '../output/eod_exceptions_report.csv'
    run_reconciliation(FRONT_OFFICE_FILE, BROKER_FILE, OUTPUT_FILE)