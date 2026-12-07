from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

#hash password
def hash_password(password:str):
    return password_hash.hash(password)


#verify password
def verify_password(password:str,hashed_password:str):
    return password_hash.verify(password,hashed_password)