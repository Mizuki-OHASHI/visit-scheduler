# Standard Library
from datetime import datetime

# Third Party Library
from fastapi import APIRouter, Request, Response, status

# First Party Library
from dao.user import AppUserDao
from lib.actor import get_actor_from_state
from schema.enum import AppUserRole
from schema.user import AppUser, AppUserCreate, AppUserUpdate

router = APIRouter(tags=["user"])
app_user_dao = AppUserDao()


@router.post(
    "/me",
    status_code=status.HTTP_204_NO_CONTENT,
    description="新規ユーザー登録",
    response_model=None,
)
def create_app_user(request: Request, app_user: AppUserCreate):
    try:
        uid = request.state.uid
    except AttributeError:
        return Response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            headers={"message": "uid is not set."},
        )

    if app_user_dao.get_by_id(uid) is not None:
        return Response(
            status_code=status.HTTP_409_CONFLICT,
            headers={"message": "user already exists."},
        )

    # 権限の昇格を防ぐため、新規登録は常に user とする (admin, dev は Firestore で直接付与する)
    app_user_with_id = AppUser(
        id=uid,
        created_at=datetime.now(),
        role=AppUserRole.user,
        **app_user.model_dump(),
    )
    app_user_dao.create(app_user_with_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=AppUser, description="ユーザー情報取得")
def get_app_user(request: Request):
    try:
        app_user = get_actor_from_state(request)
    except Exception as e:
        return Response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            headers={"message": str(e)},
        )
    return app_user


@router.put("/me", response_model=AppUser, description="自分の表示名を変更する")
def update_app_user(request: Request, update: AppUserUpdate):
    actor = get_actor_from_state(request)

    # キャッシュされている元のユーザーは変更しない
    updated = actor.model_copy(update={"display_name": update.display_name})
    app_user_dao.update(updated, ["display_name"])

    return updated
