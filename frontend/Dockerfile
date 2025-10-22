FROM node:22.14.0-alpine

WORKDIR /opt/app

RUN apk add --no-cache \
    xdg-utils \
    build-base \
    curl
# Copy dependencies and install
COPY package*.json ./
RUN npm install

# Copy source files
COPY . .

# Expose port 3000 for ECS
EXPOSE 3000

# Disable open + bind to all interfaces
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
