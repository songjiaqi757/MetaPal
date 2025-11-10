// static/js/digital-human-video.js
class DigitalHumanVideo {
    constructor() {
        this.client = null;
        this.localStream = null;
        this.remoteStream = null;
        this.isInCall = false;
        this.currentSessionId = null;
    }

    async initializeTRTC(config) {
        // 初始化TRTC客户端
        this.client = TRTC.createClient({
            mode: 'rtc',
            sdkAppId: config.sdk_app_id,
            userId: config.user_id,
            userSig: config.user_sig
        });

        // 设置事件监听
        this.setupEventListeners();
        
        // 加入房间
        await this.client.join({ roomId: config.room_id });
        await this.initializeLocalStream();
    }

    setupEventListeners() {
        this.client.on('stream-added', (event) => {
            const remoteStream = event.stream;
            this.client.subscribe(remoteStream);
        });

        this.client.on('stream-subscribed', (event) => {
            const remoteStream = event.stream;
            this.remoteStream = remoteStream;
            this.playRemoteStream(remoteStream);
        });

        this.client.on('stream-removed', (event) => {
            const remoteStream = event.stream;
            remoteStream.stop();
            this.remoteStream = null;
        });
    }

    async initializeLocalStream() {
        // 初始化本地音视频流
        this.localStream = TRTC.createStream({
            audio: true,
            video: true,
            userId: this.client.getUserId()
        });

        await this.localStream.initialize();
        this.playLocalStream();
        await this.client.publish(this.localStream);
    }

    playLocalStream() {
        this.localStream.play('local-video');
    }

    playRemoteStream(remoteStream) {
        remoteStream.play('digital-human-video');
    }

    async startDigitalHumanCall() {
        try {
            const response = await fetch('/chat/start_digital_human_call/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCsrfToken()
                }
            });

            const data = await response.json();
            
            if (data.success) {
                this.currentSessionId = data.room_id;
                await this.initializeTRTC({
                    sdk_app_id: data.user_sig.sdk_app_id,
                    user_id: data.user_sig.user_id,
                    user_sig: data.user_sig.user_sig,
                    room_id: data.room_id
                });
                
                this.isInCall = true;
                this.updateCallUI(true);
                this.showToast('数字人视频通话已连接', 'success');
            }
        } catch (error) {
            console.error('启动数字人通话失败:', error);
            this.showToast('启动失败，请重试', 'error');
        }
    }

    async sendMessageToDigitalHuman(message) {
        if (!this.isInCall) return;

        try {
            const response = await fetch('/chat/digital_human_response/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCsrfToken()
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.currentSessionId
                })
            });

            const data = await response.json();
            if (data.success) {
                // 数字人会自动通过视频流响应
                this.showToast('数字人已收到您的消息', 'success');
            }
        } catch (error) {
            console.error('发送消息失败:', error);
        }
    }

    async endCall() {
        if (this.localStream) {
            this.localStream.stop();
            this.localStream.close();
        }
        
        if (this.remoteStream) {
            this.remoteStream.stop();
            this.remoteStream = null;
        }
        
        if (this.client) {
            await this.client.leave();
        }
        
        this.isInCall = false;
        this.updateCallUI(false);
        this.showToast('通话已结束', 'info');
    }

    updateCallUI(isInCall) {
        const callStatus = document.getElementById('callStatus');
        const endCallBtn = document.querySelector('.end-call-btn');
        
        if (isInCall) {
            callStatus.textContent = '与数字人通话中...';
            endCallBtn.style.display = 'flex';
        } else {
            callStatus.textContent = '准备连接...';
            endCallBtn.style.display = 'none';
        }
    }

    getCsrfToken() {
        return document.querySelector('[name=csrfmiddlewaretoken]').value;
    }

    showToast(message, type) {
        // 使用您现有的toast实现
        if (window.chatInterface && window.chatInterface.showToast) {
            window.chatInterface.showToast(message, type);
        }
    }
}

// 全局实例
window.digitalHumanVideo = new DigitalHumanVideo();