"""
workload.py - the workload model in ONE place, used by locustfile.py and predict.py.

The mix is an ASSUMPTION (there are no analytics for a practice server):
a user mostly browses the list, sometimes opens an item, rarely asks for the
slow report. Change the numbers here and say so in REPORT.md.
"""
WEIGHTS = {
    "list": 7,     # GET /items
    "detail": 2,   # GET /items/<id>
    "report": 1,   # GET /report  (deliberately slow endpoint)
}
THINK_MIN = 0.5    # seconds, a real user pauses between actions
THINK_MAX = 1.5    # mean think time = (0.5 + 1.5) / 2 = 1.0 s
ITEM_IDS = range(1, 101)
