FROM python:3.12
WORKDIR /kartava
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
ADD . .
CMD [ "python", "gtrans3.py" ]