from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session
from fastapi import status, Depends
from . import models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)


app = FastAPI()


# @app.get("/posts")
# async def root(db: Session = Depends(get_db)):
#     listofposts = db.query(models.Post).all()
#     return listofposts

# @app.post("/create/post")
# async def create_posts(post: schemas.PostCreate, db: Session = Depends(get_db)):
#     new_post = models.Post(**post.model_dump())
#     db.add(new_post)
#     db.commit()
#     db.refresh(new_post)
#     return new_post


# class Post(BaseModel):
#     title: str
#     content: str
#     published: bool = True
    
# try:
#     conn=psycopg2.connect(host='localhost', database='fastapi', user='postgres', 
#                           password='admin', 
#                           cursor_factory=RealDictCursor)
#     cursor = conn.cursor()
#     print("Database connection successful")
# except Exception as error:
#     print("Error while connecting to database:", error)
    
# my_posts = [{"title": "title of post 1", "content": "content of post 1", "published": True, "id": 1},
#             {"title": "title of post 2", "content": "content of post 2", "published": False, "id": 2}]


# @app.get("/posts")
# def get_posts():
#     cursor.execute("SELECT * FROM posts")
#     posts = cursor.fetchall()
#     return {"data": posts}

# @app.post("/posts")
# def create_posts(post: Post):
#     cursor.execute("INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING *", 
#                    (post.title, post.content, post.published))
#     new_post = cursor.fetchone()
#     conn.commit()
#     return {"data": new_post}

# @app.put("/posts/{id}")
# def update_post(id: int, post: Post):
#     cursor.execute("UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *", 
#                    (post.title, post.content, post.published, id))
#     updated_post = cursor.fetchone()
#     conn.commit()
#     if updated_post is None:
#         raise HTTPException(status_code=404, detail=f"Post with id {id} not found")
#     return {"data": updated_post}

# @app.get("/posts/{id}")
# def get_post(id: int):
#     cursor.execute("SELECT * FROM posts WHERE id=%s", (id,))
#     post = cursor.fetchone()
#     if post is None:
#         raise HTTPException(status_code=404, detail=f"Post with id {id} not found")
#     return {"data": post}

# @app.delete("/posts/{id}")
# def delete_post(id: int):
#     cursor.execute("DELETE FROM posts WHERE id=%s RETURNING *", (id,))
#     deleted_post = cursor.fetchone()
#     conn.commit()
#     if deleted_post is None:
#         raise HTTPException(status_code=404, detail=f"Post with id {id} not found")
#     return {"data": deleted_post}


@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=schemas.UserResponse,name="Create New User",
         description="Please enter all the required fields to register a new user.")
def registerUser(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    if db.query(models.User).filter(models.User.username == user.username).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/users/login", status_code=status.HTTP_200_OK, name="Login user Api", response_model=schemas.UserResponse)
def loginUser(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid email or password")
    if user.password != payload.password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    return user

@app.get("/users", status_code=status.HTTP_200_OK, 
         response_model=list[schemas.UserResponse], 
         name="Get All Users",
         description="Api for getting all the users"
         )
def getAllUsers(db: Session = Depends(get_db)):
    listofUsers = db.query(models.User).all()
    return listofUsers


@app.put("/users/{id}", status_code=status.HTTP_200_OK, response_model=schemas.UserResponse,
         name="Edit Profile", description="Update user email, name, or password")
def updateUserProfile(id: int, user: schemas.UserUpdate, db: Session = Depends(get_db)):
    query = db.query(models.User).filter(models.User.id == id)
    if not query.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {id} not found")
    query.update(user.model_dump(exclude_unset=True), synchronize_session=False)
    db.commit()
    return query.first()

@app.get("/users/{id}", status_code=status.HTTP_200_OK, response_model=schemas.UserResponse, name="Get User by id")
def getUserById(id:int, db:Session=Depends(get_db)):
    query_result= db.query(models.User).filter(models.User.id==id).first()
    if not query_result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {id} not found")
    return query_result
    
@app.delete("/users/{id}", name="Delete user account", status_code=status.HTTP_204_NO_CONTENT)
def deleteUserAccount(id: int, db: Session = Depends(get_db)):
    query_result = db.query(models.User).filter(models.User.id == id).first()
    if not query_result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {id} not found")
    db.delete(query_result)
    db.commit()
    
@app.patch("/users/{id}/password", status_code=status.HTTP_200_OK, name="Update Password")
def updatePassword(id: int, payload: schemas.PasswordUpdate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {id} not found")
    if user.password != payload.old_password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Old password is incorrect")
    user.password = payload.new_password
    db.commit()
    return {"message": "Password updated successfully"}
