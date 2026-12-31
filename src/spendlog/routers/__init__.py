from spendlog.routers.analytics import router as analytics_router
from spendlog.routers.auth import router as auth_router
from spendlog.routers.budgets import router as budgets_router
from spendlog.routers.categories import router as categories_router
from spendlog.routers.goals import router as goals_router
from spendlog.routers.health import router as health_router
from spendlog.routers.recurring_payments import router as recurring_payments_router
from spendlog.routers.reports import router as reports_router
from spendlog.routers.tags import router as tags_router
from spendlog.routers.telegram import router as telegram_router
from spendlog.routers.telegram_bot import router as telegram_bot_router
from spendlog.routers.templates import router as templates_router
from spendlog.routers.transactions import router as transactions_router
from spendlog.routers.users import router as users_router

all_routers = [
    auth_router,
    categories_router,
    transactions_router,
    reports_router,
    health_router,
    budgets_router,
    users_router,
    analytics_router,
    tags_router,
    templates_router,
    goals_router,
    recurring_payments_router,
    telegram_router,
    telegram_bot_router,
]

__all__ = ["all_routers"]
