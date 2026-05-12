#!/usr/bin/env python3
"""
Phase 6: Monitoring and Evaluation Server
"""

import sys
import uvicorn

sys.dont_write_bytecode = True

if __name__ == "__main__":
    uvicorn.run(
        "src.monitoring_service.api:app",
        host="0.0.0.0",
        port=8004,
        reload=False,
        log_level="info"
    )
