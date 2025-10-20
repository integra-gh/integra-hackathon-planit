FROM node:22.14.0-alpine

# ENV NODE_ENV=production

WORKDIR /opt/

COPY ./package.json ./package-lock.json ./

ENV PATH /opt/node_modules/.bin:$PATH

RUN  npm install

WORKDIR /opt/app

COPY . .

# RUN npm run build

EXPOSE 3000

CMD rm -rf .next && npm run dev