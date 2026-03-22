def resolve_conflict(old_data, new_data):
    merged = old_data.copy()
    merged.update(new_data)
    return merged