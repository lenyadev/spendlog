from http.cookies import Morsel, SimpleCookie

from httpx import Response
from sqlalchemy.ext.asyncio import AsyncSession

from spendlog.core.security import hash_refresh_token
from spendlog.models import RefreshToken
from spendlog.repositories.refresh_token import RefreshTokenRepository
from spendlog.routers.auth import REFRESH_COOKIE_KEY


def parse_set_cookie(response: Response) -> Morsel:
    cookie = SimpleCookie()
    set_cookie_headers = response.headers.get_list("set-cookie")[0]
    cookie.load(set_cookie_headers)
    return cookie[REFRESH_COOKIE_KEY]


async def get_refresh_token_record(
    session: AsyncSession, raw_token: str
) -> RefreshToken | None:
    return await RefreshTokenRepository(session).get_by_hash(
        hash_refresh_token(raw_token)
    )


def raw_token_from(response: Response) -> str:
    return response.cookies[REFRESH_COOKIE_KEY]
