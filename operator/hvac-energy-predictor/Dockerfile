FROM python:3.11.13-slim

RUN mkdir /task
ADD . /task

WORKDIR /task

RUN pip install -r requirements.txt

CMD ["python", "./main.py"]
