import os

import aioboto3
from dotenv import load_dotenv
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordBearer

from utils.jwt_setup import calculate_secret_hash
from models import User

load_dotenv()

CLIENT_ID = str(os.getenv("CLIENT_ID"))
REGION = os.getenv("REGION")
SECRET = str(os.getenv("CLIENT_SECRET"))

PROFILE_NAME = os.getenv("PROFILE_NAME")

outh2_scheme = OAuth2PasswordBearer(tokenUrl="token")

cognito_idp = aioboto3.Session(region_name=REGION)


async def sign_in(user: User):
    try:
        async with cognito_idp.client(
            "cognito-idp", region_name=REGION
        ) as cognito_client:
            secret_hash = calculate_secret_hash(user.username, CLIENT_ID, SECRET)

            auth_params = {
                "USERNAME": user.username,
                "PASSWORD": user.password,
                "SECRET_HASH": secret_hash,
            }

            response = await cognito_client.initiate_auth(
                AuthFlow="USER_PASSWORD_AUTH",
                AuthParameters=auth_params,
                ClientId=CLIENT_ID,
            )

            auth_result = response["AuthenticationResult"]

            return {
                "access_token": auth_result["AccessToken"],
                "id_token": auth_result["IdToken"],
                "refresh_token": auth_result.get("RefreshToken"),
                "expires_in": auth_result["ExpiresIn"],
                "token_type": auth_result["TokenType"],
            }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


async def logout(token: str):
    try:
        async with cognito_idp.client(
            service_name="cognito-idp", region_name=REGION
        ) as cognito_client:
            response = cognito_client.global_sign_out(AccessToken=token)
            final_response = {"message": "Successfully logged out"}
            return final_response
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
