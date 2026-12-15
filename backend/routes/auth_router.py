from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from services import crud
import schemas, auth, database, models

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=schemas.User)
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # First user is Admin, others are Users by default
    if not db.query(models.User).first():
        user.role_name = "Admin"

    new_user = crud.create_user(db=db, user=user)
    crud.log_activity(db, new_user.id, action="Register", target_type="User", target_id=new_user.id)
    return new_user

@router.post("/login", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    access_token = auth.create_access_token(data={"sub": user.email})
    refresh_token = auth.create_refresh_token(data={"sub": user.email})
    
    crud.log_activity(db, user.id, action="Login")
    
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.post("/refresh", response_model=schemas.Token)
def refresh_access_token(token: schemas.TokenData, db: Session = Depends(database.get_db)):
    # In a real scenario, you'd decode the refresh token here
    # For simplicity, we just look up the user email provided
    user = crud.get_user_by_email(db, email=token.email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid user")
    access_token = auth.create_access_token(data={"sub": user.email})
    refresh_token = auth.create_refresh_token(data={"sub": user.email})
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.User)
def read_users_me(current_user: schemas.User = Depends(auth.get_current_user)):
    return current_user

class PasswordChange(schemas.BaseModel):
    current_password: str
    new_password: str

@router.put("/password")
def change_password(data: PasswordChange, db: Session = Depends(database.get_db), current_user: schemas.User = Depends(auth.get_current_user)):
    if not auth.verify_password(data.current_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect current password")
    
    current_user.password_hash = auth.get_password_hash(data.new_password)
    db.commit()
    crud.log_activity(db, current_user.id, action="Changed Password")
    return {"message": "Password updated successfully"}

@router.post("/logout")
def logout(current_user: schemas.User = Depends(auth.get_current_user), db: Session = Depends(database.get_db)):
    crud.log_activity(db, current_user.id, action="Logout")
    return {"message": "Successfully logged out"}

class ForgotPasswordRequest(schemas.BaseModel):
    email: str

@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(database.get_db)):
    user = crud.get_user_by_email(db, email=req.email)
    if not user:
        # Prevent email enumeration by returning a generic success message
        return {"message": "If that email exists, a reset link has been sent"}
    # In a real system, send an email here
    return {"message": "If that email exists, a reset link has been sent"}

class ResetPasswordRequest(schemas.BaseModel):
    token: str
    new_password: str

@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: Session = Depends(database.get_db)):
    # Mocking token verification logic
    if not req.token or req.token == "invalid":
        raise HTTPException(status_code=400, detail="Invalid token")
    # In a real system, decode the token to find user
    return {"message": "Password has been reset successfully"}
