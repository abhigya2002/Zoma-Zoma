#!/usr/bin/env python3
"""
Phase 5: Recommendation API Server
"""

import sys
import uvicorn

sys.dont_write_bytecode = True

if __name__ == "__main__":
    uvicorn.run(
        "src.recommendation_service.api:app",
        host="0.0.0.0",
        port=8003,
        reload=False,
        log_level="info"
    )
