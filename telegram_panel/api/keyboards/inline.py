"""
Inline Keyboard Layouts — professional keyboard UI for all menu pages.
Every screen has a consistent back button and breadcrumb navigation.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from ...config.constants import StrategyComponent, NotificationType, RiskParameter, ICONS
from ...models.account import Account
from ...models.trade import Position, PendingOrder


class Keyboards:
    """
    Factory for all InlineKeyboardMarkup layouts.
    Callback data format: <section>:<action>:<param>
    """

    # ─── Main Menu ──────────────────────────────────────────────────────────

    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("📊 داشبورد زنده", callback_data="nav:dashboard")],
            [InlineKeyboardButton("💹 معاملات", callback_data="nav:trading"), InlineKeyboardButton("🛡 مدیریت ریسک", callback_data="nav:risk")],
            [InlineKeyboardButton("🧠 استراتژی", callback_data="nav:strategy"), InlineKeyboardButton("📈 گزارش‌ها", callback_data="nav:reports")],
            [InlineKeyboardButton("📰 اخبار بازار", callback_data="nav:news"), InlineKeyboardButton("🔔 اعلان‌ها", callback_data="nav:notifications")],
            [InlineKeyboardButton("👤 حساب‌ها", callback_data="nav:accounts"), InlineKeyboardButton("⚙️ تنظیمات", callback_data="nav:settings"), InlineKeyboardButton("🖥 سیستم", callback_data="nav:system")],
            [InlineKeyboardButton("🔄 به‌روزرسانی وضعیت", callback_data="nav:refresh_home")],
        ])

    # ─── Dashboard ──────────────────────────────────────────────────────────

    @staticmethod
    def dashboard() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(f"{ICONS['refresh']} به‌روزرسانی", callback_data="dashboard:refresh"),
                InlineKeyboardButton(f"{ICONS['play']} شروع", callback_data="robot:start"),
                InlineKeyboardButton(f"{ICONS['pause']} توقف موقت", callback_data="robot:pause"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['stop']} توقف", callback_data="robot:stop_confirm"),
                InlineKeyboardButton(f"{ICONS['emergency']} توقف اضطراری", callback_data="robot:emergency_confirm"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home"),
            ],
        ])

    # ─── Robot Control ──────────────────────────────────────────────────────

    @staticmethod
    def robot_control() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(f"▶️ شروع ربات", callback_data="robot:start"),
                InlineKeyboardButton(f"⏸️ توقف موقت", callback_data="robot:pause"),
            ],
            [
                InlineKeyboardButton(f"▶️ ادامه‌ی کار", callback_data="robot:resume"),
                InlineKeyboardButton(f"⏹️ توقف امن", callback_data="robot:stop_confirm"),
            ],
            [
                InlineKeyboardButton(f"🚨 توقف اضطراری", callback_data="robot:emergency_confirm"),
            ],
            [
                InlineKeyboardButton(f"🔄 راه‌اندازی موتور", callback_data="robot:restart_engine_confirm"),
                InlineKeyboardButton(f"📡 اتصال مجدد MT5", callback_data="robot:restart_mt5_confirm"),
            ],
            [
                InlineKeyboardButton(f"🤖 ریستارت تلگرام", callback_data="robot:restart_telegram_confirm"),
                InlineKeyboardButton(f"🛑 خاموش‌کردن امن", callback_data="robot:shutdown_confirm"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home"),
            ],
        ])

    @staticmethod
    def confirm_action(action: str, label: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ بله، انجام بده", callback_data=f"robot:{action}_confirmed"),
                InlineKeyboardButton(f"❌ انصراف", callback_data="nav:home"),
            ],
        ])

    # ─── Accounts ───────────────────────────────────────────────────────────

    @staticmethod
    def accounts_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(f"{ICONS['add']} افزودن حساب", callback_data="accounts:add"),
                InlineKeyboardButton(f"📋 فهرست حساب‌ها", callback_data="accounts:list"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home"),
            ],
        ])

    @staticmethod
    def account_list(accounts: list[Account]) -> InlineKeyboardMarkup:
        rows = []
        for acc in accounts:
            rows.append([
                InlineKeyboardButton(
                    f"{acc.connection_icon} {acc.type_icon} {acc.name}",
                    callback_data=f"accounts:detail:{acc.id}",
                )
            ])
        rows.append([InlineKeyboardButton(f"{ICONS['add']} افزودن حساب", callback_data="accounts:add")])
        rows.append([InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home")])
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def account_detail(account: Account) -> InlineKeyboardMarkup:
        status_label = "غیرفعال‌کردن" if account.is_enabled else "فعال‌کردن"
        status_action = "disable" if account.is_enabled else "enable"
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    f"{'⏸️' if account.is_enabled else '▶️'} {status_label}",
                    callback_data=f"accounts:{status_action}:{account.id}",
                ),
                InlineKeyboardButton(
                    f"⭐ انتخاب به‌عنوان فعال",
                    callback_data=f"accounts:switch:{account.id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    f"🔄 اتصال مجدد",
                    callback_data=f"accounts:reconnect:{account.id}",
                ),
                InlineKeyboardButton(
                    f"📡 تست اتصال",
                    callback_data=f"accounts:test:{account.id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    f"{ICONS['trash']} حذف",
                    callback_data=f"accounts:delete_confirm:{account.id}",
                ),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="accounts:list"),
            ],
        ])

    @staticmethod
    def account_type_select() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("💰 واقعی", callback_data="accounts:type:real")],
            [InlineKeyboardButton("🎓 دمو", callback_data="accounts:type:demo")],
            [InlineKeyboardButton("🏆 پراپ", callback_data="accounts:type:prop_firm")],
            [InlineKeyboardButton(f"{ICONS['arrow_back']} انصراف", callback_data="accounts:cancel_add")],
        ])

    # ─── Trading ────────────────────────────────────────────────────────────

    @staticmethod
    def trading_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(f"📈 معاملات باز", callback_data="trading:positions"),
                InlineKeyboardButton(f"⏳ سفارش‌های معلق", callback_data="trading:pending"),
            ],
            [
                InlineKeyboardButton(f"📋 تاریخچه‌ی معاملات", callback_data="trading:history"),
            ],
            [
                InlineKeyboardButton(f"🔴 بستن همه", callback_data="trading:close_all_confirm"),
            ],
            [
                InlineKeyboardButton(f"🟢 بستن خریدها", callback_data="trading:close_buy_confirm"),
                InlineKeyboardButton(f"🔴 بستن فروش‌ها", callback_data="trading:close_sell_confirm"),
            ],
            [
                InlineKeyboardButton(f"💰 بستن سودده‌ها", callback_data="trading:close_profit_confirm"),
                InlineKeyboardButton(f"🔻 بستن ضررده‌ها", callback_data="trading:close_loss_confirm"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home"),
            ],
        ])

    @staticmethod
    def positions_list(positions: list[Position]) -> InlineKeyboardMarkup:
        rows = []
        for pos in positions:
            profit_str = f"+{pos.floating_profit:.2f}" if pos.floating_profit >= 0 else f"{pos.floating_profit:.2f}"
            rows.append([
                InlineKeyboardButton(
                    f"{pos.direction_icon} #{pos.ticket} {pos.symbol} {pos.volume}L | {profit_str}",
                    callback_data=f"trading:position_detail:{pos.ticket}",
                )
            ])
        rows.append([InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="trading:menu")])
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def position_detail(ticket: int) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(f"❌ بستن", callback_data=f"trading:close_confirm:{ticket}"),
                InlineKeyboardButton(f"🔄 بستن بخشی", callback_data=f"trading:partial_close:{ticket}"),
            ],
            [
                InlineKeyboardButton(f"🛡️ جابه‌جایی SL", callback_data=f"trading:move_sl:{ticket}"),
                InlineKeyboardButton(f"🎯 جابه‌جایی TP", callback_data=f"trading:move_tp:{ticket}"),
            ],
            [
                InlineKeyboardButton(f"⚖️ سربه‌سر", callback_data=f"trading:breakeven:{ticket}"),
                InlineKeyboardButton(f"📐 حد ضرر متحرک", callback_data=f"trading:trail:{ticket}"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="trading:positions"),
            ],
        ])

    # ─── Risk ───────────────────────────────────────────────────────────────

    @staticmethod
    def risk_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton(f"📊 مشاهده‌ی تنظیمات", callback_data="risk:view")],
            [
                InlineKeyboardButton(f"💹 درصد ریسک", callback_data="risk:edit:risk_percent"),
                InlineKeyboardButton(f"📦 حجم", callback_data="risk:edit:lot_size"),
            ],
            [
                InlineKeyboardButton(f"📉 ضرر روزانه", callback_data="risk:edit:daily_loss_limit"),
                InlineKeyboardButton(f"🔢 حداکثر معاملات", callback_data="risk:edit:max_concurrent_trades"),
            ],
            [
                InlineKeyboardButton(f"📡 حداکثر اسپرد", callback_data="risk:edit:max_spread_pips"),
                InlineKeyboardButton(f"📉 حداکثر افت", callback_data="risk:edit:max_drawdown_percent"),
            ],
            [
                InlineKeyboardButton(f"⚖️ نسبت R:R", callback_data="risk:edit:rr_ratio"),
                InlineKeyboardButton(f"🛑 SL (پیپ)", callback_data="risk:edit:default_sl_pips"),
                InlineKeyboardButton(f"🎯 TP (پیپ)", callback_data="risk:edit:default_tp_pips"),
            ],
            [
                InlineKeyboardButton(f"⚖️ سربه‌سر خودکار", callback_data="risk:toggle:auto_breakeven"),
                InlineKeyboardButton(f"📐 تریلینگ خودکار", callback_data="risk:toggle:auto_trailing"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home"),
            ],
        ])

    # ─── Strategy ───────────────────────────────────────────────────────────

    @staticmethod
    def strategy_menu(config=None) -> InlineKeyboardMarkup:
        def _btn(component: StrategyComponent, config) -> InlineKeyboardButton:
            enabled = config.is_component_enabled(component) if config else True
            icon = "🟢" if enabled else "🔴"
            return InlineKeyboardButton(
                f"{icon} {component.display_name}",
                callback_data=f"strategy:toggle:{component.value}",
            )

        components = list(StrategyComponent)
        rows = []
        # Pair buttons
        for i in range(0, len(components) - 1, 2):
            rows.append([
                _btn(components[i], config),
                _btn(components[i + 1], config),
            ])
        if len(components) % 2 == 1:
            rows.append([_btn(components[-1], config)])

        rows.extend([
            [
                InlineKeyboardButton(f"✅ روشن‌کردن همه", callback_data="strategy:all_on"),
                InlineKeyboardButton(f"❌ خاموش‌کردن همه", callback_data="strategy:all_off"),
            ],
            [InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home")],
        ])
        return InlineKeyboardMarkup(rows)

    # ─── Reports ────────────────────────────────────────────────────────────

    @staticmethod
    def reports_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(f"📅 روزانه", callback_data="reports:daily"),
                InlineKeyboardButton(f"📆 هفتگی", callback_data="reports:weekly"),
                InlineKeyboardButton(f"📊 ماهانه", callback_data="reports:monthly"),
            ],
            [
                InlineKeyboardButton(f"📋 تاریخچه‌ی معاملات", callback_data="reports:history"),
            ],
            [
                InlineKeyboardButton(f"⬇️ خروجی روزانه", callback_data="reports:export:daily"),
                InlineKeyboardButton(f"⬇️ خروجی ماهانه", callback_data="reports:export:monthly"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home"),
            ],
        ])

    # ─── Notifications ──────────────────────────────────────────────────────

    @staticmethod
    def notifications_menu(settings: list = None) -> InlineKeyboardMarkup:
        rows = []
        settings_map = {s.notification_type: s for s in (settings or [])}

        for ntype in NotificationType:
            setting = settings_map.get(ntype)
            enabled = setting.enabled if setting else True
            icon = "🔔" if enabled else "🔕"
            rows.append([
                InlineKeyboardButton(
                    f"{icon} {ntype.icon} {ntype.display_name}",
                    callback_data=f"notif:toggle:{ntype.value}",
                )
            ])

        rows.extend([
            [
                InlineKeyboardButton(f"🔔 روشن‌کردن همه", callback_data="notif:all_on"),
                InlineKeyboardButton(f"🔕 خاموش‌کردن همه", callback_data="notif:all_off"),
            ],
            [InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home")],
        ])
        return InlineKeyboardMarkup(rows)

    # ─── System ─────────────────────────────────────────────────────────────

    @staticmethod
    def system_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton(f"📊 وضعیت سیستم", callback_data="system:stats"),
                InlineKeyboardButton(f"📋 لاگ‌ها", callback_data="system:logs"),
            ],
            [
                InlineKeyboardButton(f"⏱️ زمان فعالیت", callback_data="system:uptime"),
                InlineKeyboardButton(f"🌐 شبکه", callback_data="system:network"),
            ],
            [
                InlineKeyboardButton(f"👥 کاربران", callback_data="system:users"),
                InlineKeyboardButton(f"📋 گزارش رویدادها", callback_data="system:audit"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['refresh']} به‌روزرسانی", callback_data="system:refresh"),
            ],
            [
                InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home"),
            ],
        ])

    @staticmethod
    def users_menu(users: list = None) -> InlineKeyboardMarkup:
        rows = []
        for user in (users or []):
            rows.append([
                InlineKeyboardButton(
                    f"{user.role_icon} {user.display_name}",
                    callback_data=f"system:user_detail:{user.telegram_id}",
                )
            ])
        rows.append([InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="system:menu")])
        return InlineKeyboardMarkup(rows)

    @staticmethod
    def user_role_select(telegram_id: int) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton(f"👑 مالک", callback_data=f"system:set_role:{telegram_id}:owner")],
            [InlineKeyboardButton(f"🛡️ مدیر", callback_data=f"system:set_role:{telegram_id}:admin")],
            [InlineKeyboardButton(f"👁️ بیننده", callback_data=f"system:set_role:{telegram_id}:viewer")],
            [InlineKeyboardButton(f"🚫 مسدود", callback_data=f"system:set_role:{telegram_id}:blocked")],
            [InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="system:users")],
        ])

    # ─── Settings ───────────────────────────────────────────────────────────

    @staticmethod
    def settings_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton(f"🔑 تغییر توکن ربات", callback_data="settings:token")],
            [InlineKeyboardButton(f"👥 مدیریت ادمین‌ها", callback_data="settings:admins")],
            [InlineKeyboardButton(f"⏱️ مهلت نشست", callback_data="settings:session_timeout")],
            [InlineKeyboardButton(f"🔒 ساخت کلید رمز", callback_data="settings:gen_key")],
            [InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data="nav:home")],
        ])

    # ─── Generic ────────────────────────────────────────────────────────────

    @staticmethod
    def back_only(destination: str = "nav:home") -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton(f"{ICONS['arrow_back']} بازگشت", callback_data=destination)],
        ])

    @staticmethod
    def confirm_cancel(confirm_data: str, cancel_data: str = "nav:home") -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ تأیید", callback_data=confirm_data),
                InlineKeyboardButton("❌ انصراف", callback_data=cancel_data),
            ],
        ])
