from fastapi import FastAPI

app = FastAPI(
    title="PortfolioShield AI",
    description="Secure financial investment research platform",
    version="1.0.0"
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}