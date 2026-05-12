#!/usr/bin/env python3
"""
Phase 5: Recommendation API Server
"""

import os
import sys
import uvicorn

sys.dont_write_bytecode = True

if __name__ == "__main__":
    uvicorn.run(
        "src.recommendation_service.api:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8003)),
        reload=False,
        log_level="info"
    )
