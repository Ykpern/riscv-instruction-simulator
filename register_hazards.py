"""Register read/write dependency and pipeline hazard accounting."""

import re

def analyze(data):
    last_write={}; hazards=[]; instructions=[]
    for index,text in enumerate(data["instructions"]):
        fields=re.split(r"[\s,]+",text.strip())
        if len(fields)<4 or fields[0] not in {"addi","add","sub"}:
            instructions.append({"index":index,"valid":False}); continue
        op,dest,left,right=fields
        reads=[left]+([right] if op!="addi" else [])
        if any(not re.fullmatch(r"x(?:[0-9]|[12][0-9]|3[01])",reg) for reg in [dest]+reads):
            instructions.append({"index":index,"valid":False}); continue
        for reg in reads:
            if reg in last_write:
                hazards.append({"consumer":index,"producer":last_write[reg],"register":reg,"distance":index-last_write[reg]})
        if dest!="x0": last_write[dest]=index
        instructions.append({"index":index,"valid":True,"read":reads,"write":None if dest=="x0" else dest})
    return {"instructions":instructions,"raw_hazards":hazards,"invalid":sum(not r["valid"] for r in instructions)}
