import inspect

def row_to_model(cls, row):
    params = inspect.signature(cls.__init__).parameters
    fields = [p for p in params if p != "self"]
    data = row._mapping
    return cls(**{f: data[f] for f in fields})