# layout.py
LAYOUT = {
    "columns": [1, 1.4],
    "gap": "large",
    "left_sections": ["material", "source", "value", "target", "button"],
    "right_sections": ["input", "result", "path", "status", "warnings", "chart"],
    "labels": {
        "material": "Type of Material",
        "source": "Source scale",
        "value": "Value",
        "target": "Target scale",
        "button": "Convert",
        "result": "Result",
        "left_header": "Data",
        "right_header": "Result",
        "info": "Fill in the data on the left and click **Convert**.",
        "no_conversion": "No reachable conversion from {src} in this profile.",
        "range_caption": "Range for {src}: {lo}–{hi}",
    },
    "show_chart": True,
    "show_path": True,
    "show_status": True,
    "cache_chart": True,
}