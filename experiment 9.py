"""
inner_join.py
Implements a basic inner_join(left_rows, right_rows, left_key, right_key).
Input rows are lists of dicts (commonly from CSV loader).
Returns list of merged dicts.
If both sides share column names other than the join keys, the right-side columns
are suffixed with '_r' to avoid collision.
"""

from typing import List, Dict

def inner_join(
    left: List[Dict[str, str]],
    right: List[Dict[str, str]],
    left_key: str,
    right_key: str,
    select_columns: Dict[str, str] = None
) -> List[Dict[str, str]]:
    """
    Basic inner join:
      - left_key: column name in left rows
      - right_key: column name in right rows
      - select_columns: optional mapping new_name -> "side.column" e.g. {'person_name': 'left.name'}
    Returns merged rows as dicts.
    """
    # Build index on right side for fast lookup (many-to-one or one-to-many)
    right_index = {}
    for r in right:
        key = r.get(right_key)
        right_index.setdefault(key, []).append(r)

    result = []
    for l in left:
        lval = l.get(left_key)
        matches = right_index.get(lval, [])
        for r in matches:
            merged = {}
            # Start with left's keys
            for k, v in l.items():
                merged[k] = v
            # Add right's keys, avoiding collisions by suffixing with '_r' if needed
            for k, v in r.items():
                if k == right_key and k == left_key:
                    # join key is same name; keep single copy (already set from left)
                    continue
                if k in merged:
                    merged[f"{k}_r"] = v
                else:
                    merged[k] = v
            # If select_columns mapping provided, project accordingly
            if select_columns:
                projected = {}
                for new_name, source in select_columns.items():
                    side, col = source.split('.', 1)  # "left.name" or "right.age"
                    if side == 'left':
                        projected[new_name] = l.get(col)
                    else:
                        projected[new_name] = r.get(col)
                result.append(projected)
            else:
                result.append(merged)
    return result

# Example usage
if __name__ == '__main__':
    employees = [
        {'emp_id': '1', 'name': 'Alice', 'dept_id': 'D1'},
        {'emp_id': '2', 'name': 'Bob',   'dept_id': 'D2'},
        {'emp_id': '3', 'name': 'Clara', 'dept_id': 'D1'},
    ]

    departments = [
        {'dept_id': 'D1', 'dept_name': 'Engineering'},
        {'dept_id': 'D2', 'dept_name': 'HR'},
    ]

    print('Inner join on dept_id:')
    joined = inner_join(employees, departments, left_key='dept_id', right_key='dept_id')
    for row in joined:
        print(row)

    # Using select_columns to rename and pick a subset:
    print('\nProjected join:')
    projection = {'employee': 'left.name', 'department': 'right.dept_name'}
    for row in inner_join(employees, departments, 'dept_id', 'dept_id', select_columns=projection):
        print(row)
