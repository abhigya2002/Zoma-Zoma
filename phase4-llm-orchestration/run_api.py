import sys

import uvicorn

sys.dont_write_bytecode = True


if __name__ == "__main__":
    uvicorn.run("src.phase4_service.api:app", host="0.0.0.0", port=8002, reload=False)
