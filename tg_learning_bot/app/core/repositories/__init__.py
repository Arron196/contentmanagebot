"""数据访问层集合。"""
from tg_learning_bot.app.core.repositories.content import ContentRepository
from tg_learning_bot.app.core.repositories.projects import ProjectsRepository
from tg_learning_bot.app.core.repositories.progress import ProgressRepository
from tg_learning_bot.app.core.repositories.redemption_codes import RedemptionCodesRepository
from tg_learning_bot.app.core.repositories.redemption_usages import RedemptionUsagesRepository
from tg_learning_bot.app.core.repositories.series import SeriesRepository
from tg_learning_bot.app.core.repositories.subscriptions import SubscriptionPlansRepository, SubscriptionsRepository
from tg_learning_bot.app.core.repositories.users import UsersRepository

__all__ = [
    "ContentRepository",
    "ProjectsRepository",
    "ProgressRepository",
    "RedemptionCodesRepository",
    "RedemptionUsagesRepository",
    "SeriesRepository",
    "SubscriptionPlansRepository",
    "SubscriptionsRepository",
    "UsersRepository",
]
