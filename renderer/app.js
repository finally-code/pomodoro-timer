/* ============================================
   番茄钟 - 核心逻辑
   ============================================ */

// ---- 常量 ----
const FOCUS_TIME = 25 * 60;   // 25 分钟（秒）
const BREAK_TIME = 5 * 60;    // 5 分钟（秒）
const RING_CIRCUMFERENCE = 2 * Math.PI * 88; // ≈ 552.92

// ---- 模式枚举 ----
const MODE = {
  FOCUS: 'focus',
  BREAK: 'break',
};

// ---- DOM 引用 ----
const timerText = document.getElementById('timer-text');
const modeLabel = document.getElementById('mode-label');
const progressRing = document.getElementById('progress-ring-fill');
const btnToggle = document.getElementById('btn-toggle');
const btnToggleIcon = btnToggle.querySelector('.btn-icon');
const btnToggleText = btnToggle.querySelector('.btn-text');
const btnReset = document.getElementById('btn-reset');
const pomodoroCount = document.getElementById('pomodoro-count');
const timerSection = document.querySelector('.timer-section');

// ---- 状态 ----
let currentMode = MODE.FOCUS;
let totalSeconds = FOCUS_TIME;
let remainingSeconds = FOCUS_TIME;
let timerInterval = null;
let isRunning = false;
let completedPomodoros = 0;

// ---- 初始化 ----
progressRing.style.strokeDasharray = RING_CIRCUMFERENCE;
progressRing.style.strokeDashoffset = '0';
updateDisplay();

// ---- 按钮事件 ----
btnToggle.addEventListener('click', toggleTimer);
btnReset.addEventListener('click', resetTimer);

// ---- 切换 开始/暂停 ----
function toggleTimer() {
  if (isRunning) {
    pauseTimer();
  } else {
    startTimer();
  }
}

function startTimer() {
  isRunning = true;
  updateButtonState();
  if (window.electronAPI) updateTray();

  timerInterval = setInterval(() => {
    remainingSeconds--;
    updateDisplay();

    if (remainingSeconds <= 0) {
      completeTimer();
    }
  }, 1000);
}

function pauseTimer() {
  isRunning = false;
  updateButtonState();
  if (window.electronAPI) updateTray();
  clearInterval(timerInterval);
  timerInterval = null;
}

// ---- 重置 ----
function resetTimer() {
  clearInterval(timerInterval);
  timerInterval = null;
  isRunning = false;
  totalSeconds = currentMode === MODE.FOCUS ? FOCUS_TIME : BREAK_TIME;
  remainingSeconds = totalSeconds;
  timerSection.classList.remove('flash');
  updateButtonState();
  updateDisplay();
  if (window.electronAPI) updateTray();
}

// ---- 计时完成 ----
function completeTimer() {
  clearInterval(timerInterval);
  timerInterval = null;
  isRunning = false;

  // 播放提示音
  playNotificationSound();

  // 闪烁效果
  timerSection.classList.add('flash');
  setTimeout(() => timerSection.classList.remove('flash'), 3600);

  if (currentMode === MODE.FOCUS) {
    // 完成一个番茄
    completedPomodoros++;
    pomodoroCount.textContent = completedPomodoros;

    // 发送通知
    sendNotification('🍅 专注完成！', `已完成 ${completedPomodoros} 个番茄，休息一下吧～`);

    // 切换到休息模式
    currentMode = MODE.BREAK;
    totalSeconds = BREAK_TIME;
    remainingSeconds = BREAK_TIME;
    progressRing.classList.add('break-mode');
    modeLabel.textContent = '休息时间';
  } else {
    // 休息结束
    sendNotification('☕ 休息结束！', '准备好开始下一个番茄了吗？');

    // 切换回专注模式
    currentMode = MODE.FOCUS;
    totalSeconds = FOCUS_TIME;
    remainingSeconds = FOCUS_TIME;
    progressRing.classList.remove('break-mode');
    modeLabel.textContent = '专注时间';
  }

  updateButtonState();
  updateDisplay();
  if (window.electronAPI) updateTray();
}

// ---- 格式化时间 ----
function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

// ---- 更新显示 ----
function updateDisplay() {
  timerText.textContent = formatTime(remainingSeconds);

  // 更新进度环
  const progress = remainingSeconds / totalSeconds;
  const offset = RING_CIRCUMFERENCE * (1 - progress);
  progressRing.style.strokeDashoffset = offset;
}

// ---- 更新按钮状态 ----
function updateButtonState() {
  if (isRunning) {
    btnToggleIcon.textContent = '⏸';
    btnToggleText.textContent = '暂停';
  } else {
    btnToggleIcon.textContent = '▶';
    btnToggleText.textContent = '开始';
  }
}

// ---- 更新托盘提示 ----
function updateTray() {
  if (window.electronAPI) {
    const modeStr = currentMode === MODE.FOCUS ? '专注' : '休息';
    const runStr = isRunning ? '▶' : '⏸';
    window.electronAPI.updateTrayTooltip(
      `🍅 ${runStr} ${formatTime(remainingSeconds)} - ${modeStr}`
    );
  }
}

// ---- 发送桌面通知 ----
function sendNotification(title, body) {
  if (window.electronAPI) {
    window.electronAPI.sendNotification(title, body);
  }
}

// ---- 播放提示音 ----
let _audioCtx = null;
function playNotificationSound() {
  try {
    if (!_audioCtx) _audioCtx = new (window.AudioContext || window.webkitAudioContext)();

    // 简短的三音旋律
    const notes = [523.25, 659.25, 783.99]; // C5, E5, G5
    const duration = 0.15;
    const gap = 0.08;

    notes.forEach((freq, i) => {
      const startTime = _audioCtx.currentTime + i * (duration + gap);

      const osc = _audioCtx.createOscillator();
      const gain = _audioCtx.createGain();

      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, startTime);

      gain.gain.setValueAtTime(0, startTime);
      gain.gain.linearRampToValueAtTime(0.3, startTime + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, startTime + duration);

      osc.connect(gain);
      gain.connect(_audioCtx.destination);

      osc.start(startTime);
      osc.stop(startTime + duration);
    });
  } catch (e) {
    // Web Audio API 不可用时静默处理
    console.warn('Audio not available:', e);
  }
}