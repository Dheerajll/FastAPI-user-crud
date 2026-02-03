from fastapi import APIRouter

router  =APIRouter(
    tags=['test'],
    prefix="/test"
)


@router.get('/random')
def random():
    return "If you are here that means you are logged in great."