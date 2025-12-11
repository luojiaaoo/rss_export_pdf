FROM rockylinux/rockylinux:8.10 as python-base

# replace to aliyun source, and install build dependencies
RUN sed -e 's|^mirrorlist=|#mirrorlist=|g' \
    -e 's|^#baseurl=http://dl.rockylinux.org/$contentdir|baseurl=https://mirrors.aliyun.com/rockylinux|g' \
    -i.bak \
    /etc/yum.repos.d/Rocky-*.repo && \
    dnf makecache && \
    yum install -y gcc openssl-devel bzip2-devel libffi-devel zlib-devel wget make findutils readline-devel tk-devel sqlite-devel gdbm-devel xz-devel ncurses-devel libuuid-devel

# download, compile and install python3.12.12
RUN wget https://mirrors.tuna.tsinghua.edu.cn/python/3.12.12/Python-3.12.12.tgz && \
    tar -xvf Python-3.12.12.tgz && \
    cd Python-3.12.12 && \
    ./configure --enable-optimizations --prefix=/usr/local/python3.12 && \
    make -j && \
    make altinstall

RUN ln -s /usr/local/python3.12/bin/python3.12 /usr/bin/python && \
    ln -s /usr/local/python3.12/bin/pip3.12 /usr/bin/pip
    
RUN pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple

# create a slim image with python3.12 installed
FROM rockylinux/rockylinux:8.10

# move python3.12 from the base image
COPY --from=python-base /usr/local/python3.12 /usr/local/python3.12
RUN ln -s /usr/local/python3.12/bin/python3.12 /usr/bin/python && \
    ln -s /usr/local/python3.12/bin/pip3.12 /usr/bin/pip && \
    ln -s /usr/local/python3.12/bin/uv /usr/bin/uv && \
    ln -s /usr/local/python3.12/bin/uvx /usr/bin/uvx

# 拷贝项目文件
RUN mkdir /app
WORKDIR /app
COPY .python-version main.py pyproject.toml uv.lock ./

# 安装chrome
RUN sed -e 's|^mirrorlist=|#mirrorlist=|g' \
    -e 's|^#baseurl=http://dl.rockylinux.org/$contentdir|baseurl=https://mirrors.aliyun.com/rockylinux|g' \
    -i.bak \
    /etc/yum.repos.d/Rocky-*.repo && \
    dnf makecache && \
    yum install epel-release -y && \
    yum install chromium -y && \
    yum install Xvfb -y

# 下载依赖包
RUN uv venv .venv && \
    . .venv/bin/activate && \
    export UV_DEFAULT_INDEX="https://pypi.tuna.tsinghua.edu.cn/simple" && \
    uv sync

# 处理dissionpage的BUG
COPY fix/web.py .venv/lib/python3.12/site-packages/DrissionPage/_functions/web.py

# 启动服务
CMD ["uv", "run", "python", "main.py"]