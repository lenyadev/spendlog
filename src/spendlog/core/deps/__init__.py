from spendlog.core.deps.analytics import AnalyticsServiceDep
from spendlog.core.deps.auth import (
    AuthServiceDep,
    CurrentUserDep,
    oauth2_scheme,
)
from spendlog.core.deps.budget import BudgetServiceDep
from spendlog.core.deps.category import CategoryServiceDep
from spendlog.core.deps.goal import GoalServiceDep
from spendlog.core.deps.recurring_payment import RecurringPaymentServiceDep
from spendlog.core.deps.report_export import ReportExportServiceDep
from spendlog.core.deps.session import SessionDep, SettingsDep
from spendlog.core.deps.tag import TagServiceDep
from spendlog.core.deps.telegram import (
    TelegramActionServiceDep,
    TelegramNotificationServiceDep,
    TelegramServiceDep,
)
from spendlog.core.deps.template import TemplateServiceDep
from spendlog.core.deps.transaction import TransactionServiceDep
from spendlog.core.deps.uow import UowDep
from spendlog.core.deps.user import UserServiceDep

all_deps = [
    AnalyticsServiceDep,
    AuthServiceDep,
    BudgetServiceDep,
    CategoryServiceDep,
    CurrentUserDep,
    GoalServiceDep,
    SessionDep,
    SettingsDep,
    TagServiceDep,
    TemplateServiceDep,
    TransactionServiceDep,
    TelegramActionServiceDep,
    TelegramNotificationServiceDep,
    TelegramServiceDep,
    UowDep,
    UserServiceDep,
    oauth2_scheme,
    RecurringPaymentServiceDep,
    ReportExportServiceDep,
]
__all__ = ["all_deps"]
