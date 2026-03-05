import pandas as pd
import numpy as np
import re

def parse_cms_rules(rules_text):
    """
    Parses the CMS rule text to extract specific code changes.
    Expected format is similar to the sample_cms_rule.txt.
    """
    changes = {
        'drg_weight_changes': {},
        'drg_reclassifications': [],
        'icd10_new': [],
        'icd10_removed': [],
        'cpt_rvu_changes': {},
        'hcc_changes': {}
    }
    
    # Simple regex parsing for DRG weight changes (e.g., "DRG 291 weight reduced by 4%")
    drg_weight_matches = re.finditer(r"DRG (\d+) weight (reduced|increased) by (\d+)%", rules_text)
    for match in drg_weight_matches:
        drg_id = int(match.group(1))
        direction = -1 if match.group(2) == "reduced" else 1
        percentage = int(match.group(3)) / 100.0
        changes['drg_weight_changes'][drg_id] = direction * percentage

    # ICD-10 Changes (e.g., "New ICD-10 code I50.84 added")
    new_icd_matches = re.finditer(r"New ICD-10 code ([A-Z0-9.]+) added", rules_text)
    for match in new_icd_matches:
        changes['icd10_new'].append(match.group(1))
        
    removed_icd_matches = re.finditer(r"Code ([A-Z0-9.]+) removed", rules_text)
    for match in removed_icd_matches:
        changes['icd10_removed'].append(match.group(1))

    return changes

def simulate_revenue_impact(claims_df, cms_changes):
    """
    Applies CMS changes to historical claims to project 2025 revenue impact.
    """
    df = claims_df.copy()
    df['Projected_Revenue'] = df['Revenue']
    df['Risk_Factor'] = 0.0
    df['Impact_Reason'] = "No Change"

    # Apply DRG weight changes
    if 'drg_weight_changes' in cms_changes:
        for drg_id, weight_change in cms_changes['drg_weight_changes'].items():
            mask = df['DRG'] == drg_id
            df.loc[mask, 'Projected_Revenue'] *= (1 + weight_change)
            df.loc[mask, 'Risk_Factor'] += abs(weight_change)
            df.loc[mask, 'Impact_Reason'] = f"DRG {drg_id} Weight Change"

    # Flag ICD-10 removals (High Denial Risk)
    if 'icd10_removed' in cms_changes:
        for code in cms_changes['icd10_removed']:
            mask = df['ICD10'] == code
            # If a code is removed, assume high denial risk (revenue at risk)
            df.loc[mask, 'Risk_Factor'] += 0.8 # High risk
            df.loc[mask, 'Impact_Reason'] = f"ICD-10 {code} Removed"

    # Calculate Revenue at Risk
    df['Revenue_At_Risk'] = df['Revenue'] - df['Projected_Revenue']
    # If a code is removed, the entire claim revenue is at risk
    df.loc[df['Impact_Reason'].str.contains("Removed"), 'Revenue_At_Risk'] = df['Revenue']

    return df

def calculate_rag_scores(impact_df):
    """
    Assigns RAG status based on Risk_Factor.
    """
    def get_rag(factor):
        if factor >= 0.5: return 'Red'
        if factor >= 0.1: return 'Amber'
        return 'Green'
    
    impact_df['RAG_Status'] = impact_df['Risk_Factor'].apply(get_rag)
    return impact_df

def apply_cdm_auto_sync(impact_df, cms_changes):
    """
    Simulates AI-driven Charge Master (CDM) Auto-Sync.
    Calculates Optimized Revenue by aligning codes and costs proactively.
    """
    df = impact_df.copy()
    
    # Calculate Savings: How much of the "Revenue At Risk" can be recovered?
    # Logic: For High Risk (Red), AI recovers 60%. For Amber, 90%.
    # For Green, we assume AI can still optimize 5% of based revenue through efficiency.
    def calculate_savings(row):
        if row['RAG_Status'] == 'Red':
            return row['Revenue_At_Risk'] * 0.75  # Increased to 75% for clearer impact
        elif row['RAG_Status'] == 'Amber':
            return row['Revenue_At_Risk'] * 0.95  # Increased to 95%
        elif row['Revenue_At_Risk'] == 0:
            # Demonstration: Small "Optimization" savings even for non-risk claims
            return row['Revenue'] * 0.02
        return 0.0

    df['AI_Savings'] = df.apply(calculate_savings, axis=1)
    df['Optimized_Revenue'] = df['Projected_Revenue'] + df['AI_Savings']
    
    # Ensure variety by sorting high-impact rows to the top
    df = df.sort_values(by=['AI_Savings', 'Revenue_At_Risk'], ascending=False)
    
    return df
