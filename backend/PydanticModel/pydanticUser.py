from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator
import re    #Regular Expression-->python built in module used to search strings,match,validate and replace



def validate_gmail(email: str):
    domain = email.rsplit("@", 1)[-1].lower()

    if domain != "gmail.com":
        raise ValueError("Only Gmail addresses are allowed")

    return email

#Register
class UserCreate(BaseModel):
    user_name: str = Field(min_length=3, max_length=50)
    user_email: EmailStr
    password: str = Field(min_length=8)
    phone_number: str | None = Field(default=None, min_length=8, max_length=16)

    @field_validator("user_email")  #decorator -->custom validation will be applied to email field
    @classmethod   #binds method with class thats why first parameter is cls
    def gmail_only(cls, value):     #cls-->represents current pydantic class
        return validate_gmail(value)

    @field_validator("user_name")
    @classmethod
    def validate_username(cls, value):
        value = value.strip()    #strip--> removes spaces from starting and ending

        if not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*", value):
            raise ValueError(
                "Name must contain only English letters and spaces. "
                "Numbers, special characters and emojis are not allowed."
            )
        return value


    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if " " in value:
            raise ValueError("Password must not contain spaces.")

        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain uppercase letters.")

        if not any(not char.isalnum() for char in value):
            raise ValueError("Password must contain only alphanumeric characters.")

        return value

    @field_validator("phone_number", mode="before")
    @classmethod
    def validate_phone_number(cls, value):

        if value is None or value == "":
            return None

        value = str(value)

        # Exactly 10 digits, starting with 6-9
        if not re.fullmatch(r"[6-9]\d{9}", value):
            raise ValueError(
                "Phone number must contain exactly 10 digits and start with 6-9."
            )

        # Reject four or more consecutive identical digits
        if re.search(r"(\d)\1{3,}", value):
            raise ValueError(
                "Phone number cannot contain 4 or more consecutive identical digits."
            )

        return value


#Login
class UserLogin(BaseModel):
    user_email: EmailStr
    password: str

    @field_validator("user_email")
    @classmethod
    def gmail_only(cls, value):
        return validate_gmail(value)

#Response
class UserResponse(BaseModel):
    user_id: int
    user_name: str
    user_email: EmailStr
    phone_number: str | None = None
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str
