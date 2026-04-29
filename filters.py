import pandas as pd

def apply_filters(result_df, filters):
  if not filters:
    return result_df

  mask = pd.Series(True, index=result_df.index)

  for col, op, val in filters:
    if col not in result_df.columns:
      continue
    
    if op == '<':
      mask &= result_df[col] < val
    elif op == '<=':
      mask &= result_df[col] <= val
    elif op == '>':
      mask &= result_df[col] > val
    elif op == '>=':
      mask &= result_df[col] >= val
    elif op == '==':
      mask &= result_df[col] == val
    elif op == '!=':
      mask &= result_df[col] != val

  return result_df[mask]