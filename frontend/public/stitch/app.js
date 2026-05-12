(function () {
  const API_BASE = "http://localhost:8000/api";
  const LANGUAGE_KEY = "wayfarer-language";
  const AUTH_TOKEN_KEY = "wayfarer-auth-token";
  const SETTINGS_PREFERENCES_KEY = "wayfarer-settings-preferences";
  const LOGIN_PAGE = "/stitch/login.html";

  const TRANSLATIONS = {
    en: {
      common: {
        dashboard: "Dashboard",
        stats: "Order Stats",
        imports: "Import/Export",
        settings: "Settings",
        executiveTravel: "Executive Travel",
        executiveWayfarer: "Executive Wayfarer",
        language: "Language",
        english: "English",
        simplifiedChinese: "简体中文",
        traditionalChinese: "繁體中文",
        refresh: "Refresh",
        process: "Process",
        processing: "Processing...",
        processed: "Processed",
        pending: "Pending",
        completed: "Completed",
        noData: "No data",
        noImportFiles: "No import files yet",
        noAccounts: "Add a platform account in Settings before importing files.",
        requestFailed: "Request failed",
        requestId: "Request ID",
        uploadFailed: "Upload failed",
        createFailed: "Create failed",
        save: "Save",
        active: "Active",
        inactive: "Inactive",
        statusConfirmed: "Confirmed",
        statusPending: "Pending",
        statusCancelled: "Cancelled",
        statusCancelling: "Cancelling",
        statusRescheduled: "Rescheduled",
        statusUnknown: "Unknown",
        awaitingSync: "Awaiting Sync",
        live: "Live",
      },
      dashboardPage: {
        searchPlaceholder: "Search orders, clients, or flight IDs...",
        title: "Order Manifest",
        subtitle:
          "Oversee and manage incoming travel requests across global booking platforms with real-time status tracking and archival capabilities.",
        processedToday: "Processed Today",
        syncStatus: "Sync Status",
        dateRange: "Oct 24, 2023 - Oct 31, 2023",
        platformAll: "Platform: All Sources",
        exportCsv: "Export CSV",
        createManual: "Create Manual Order",
        tableTime: "Booked At",
        tableDate: "Date",
        tableSource: "Source Platform",
        tablePlacer: "Order Placer",
        tableEmail: "Email",
        tablePax: "Passengers",
        tableStatus: "Status",
        bookedAt: "Booked At",
        travelDate: "Travel Date",
        orderDetails: "Order Details",
        detailClose: "Close",
        detailBasic: "Basic Information",
        detailCustomer: "Customer Information",
        detailProduct: "Product Information",
        detailRaw: "Original Payload",
        detailOrderId: "Order ID",
        detailSupplierOrderId: "Supplier Order ID",
        detailPlatform: "Platform",
        detailCustomerName: "Customer Name",
        detailPhone: "Phone",
        detailEmail: "Email",
        detailProductName: "Product Name",
        detailProductCode: "Product Code",
        detailRemarks: "Remarks",
        detailStatus: "Status",
        detailPax: "Passengers",
        detailAmount: "Amount",
        showingOrders: "Showing {range} of {total} orders",
        unnamedCustomer: "Unnamed Customer",
        tbd: "TBD",
        platformFilterLabel: "Platform",
        allPlatforms: "All Sources",
        accountFilterLabel: "Account",
        allAccounts: "All Accounts",
        statusFilterLabel: "Status",
        allStatuses: "All Statuses",
        noMatchingOrders: "No matching orders",
        startDate: "Start",
        endDate: "End",
        dateFilterLabel: "Date Range",
        bookedDateFilterLabel: "Booked Time",
        travelDateFilterLabel: "Travel Time",
        exportFileName: "dashboard-orders",
        pageSize: "Per Page",
        pageSummary: "Page {current} of {total}",
      },
      importsPage: {
        searchPlaceholder: "Search orders, manifests, or files...",
        title: "Order Exchange",
        subtitle: "Manage inbound logistics and data synchronization.",
        viewAuditLog: "View Audit Log",
        uploadTitle: "Import Spreadsheets",
        uploadHintTitle: "Click to upload or drag and drop",
        uploadHintSubtitle: "XLSX, CSV or XML files up to 25MB",
        recognitionTitle: "Neural Recognition Active",
        progressLabel: "Current Filter Summary",
        waitingTask: "Waiting for the next sync task",
        pendingOrdersTitle: "Pending/Received Orders",
        pendingOrdersSubtitle: "Real-time queue of incoming travel requests.",
        exportExcel: "Export to Excel",
        tableOrderRef: "Order Ref",
        tableFileName: "File Name",
        tableClient: "Client",
        tableDestination: "Destination",
        tableValue: "Value",
        tableStatus: "Status",
        exceptionMessage: "Issue",
        exceptionType: "Type",
        exceptionRow: "Row",
        pageSummary: "Page {current} of {total}",
        uploadTime: "File Uploaded",
        noTodayIssueFiles: "No issue files processed today",
        noVisibleImportFiles: "No pending files or issue files for today",
        showingQueue: "Showing {shown} of {total} records. Use filters for specific timeframes or client accounts.",
        validationTitle: "Automated Validation Logic",
        validationBody:
          "Every imported spreadsheet undergoes schema validation before final database insertion. The workflow checks required columns, date formatting, duplicate fingerprints, and order identity consistency for every platform feed.",
        activeSchema: "Active Schema",
        databaseHealth: "Database Health",
        operational: "Operational",
        uploading: "Uploading {name}...",
        processReady: "Ready",
        processPending: "Pending",
      },
      statsPage: {
        searchPlaceholder: "Search order statistics, platforms, or changes...",
        title: "Order Statistics Overview",
        subtitle: "Focus on order volume, status structure, and change history.",
        exportReport: "Export Data",
        resetFilters: "Reset",
        filterRange: "Time Range",
        filterPlatform: "Platform",
        filterAccount: "Account",
        allPlatforms: "All Platforms",
        allAccounts: "All Accounts",
        totalOrders: "Total Orders",
        confirmedOrders: "Confirmed Orders",
        cancelledOrders: "Cancelled Orders",
        pendingOrders: "Pending Orders",
        changedOrders: "Changed Orders",
        uniqueProducts: "Products",
        orderTrendTitle: "Order Data Trend",
        orderTrendSubtitle: "Total, confirmed, and cancelled orders over time.",
        orderLegendTotal: "Total",
        orderLegendConfirmed: "Confirmed",
        orderLegendCancelled: "Cancelled",
        orderChangesTitle: "Order Change Records",
        orderChangesSubtitle: "Recent status and field changes captured during synchronization.",
        bookedDateRange: "Booked Time",
        travelDateRange: "Travel Time",
        orderChangeType: "Change Type",
        orderChangePlatform: "Platform",
        allChangeTypes: "All Types",
        tableTime: "Time",
        tableType: "Type",
        tableOrderId: "Order ID",
        tablePlatform: "Platform",
        tableChangeSummary: "Change Summary",
        noRecentChanges: "No recent changes",
      },
      settingsPage: {
        title: "Settings",
        subtitle: "Manage your personal profile and application experience.",
        searchPlaceholder: "Search preferences...",
        notifications: "Notifications",
        applicationPreferences: "Application Preferences",
        accountSecurity: "Account Security",
        addPlatformAccount: "Add Platform Account",
        connectedAccounts: "Connected Accounts",
        editAccount: "Edit",
        deleteAccount: "Delete",
        updatePlatformConfig: "Update Platform Configuration",
        cancelEdit: "Cancel",
        noConnectedAccounts: "No platform accounts yet",
        accountNamePlaceholder: "Account name, for example KKday Main Account",
        importDirPlaceholder: "Import directory, for example E:\\project\\travel_in_tw\\sample_data",
        savePlatformConfig: "Save Platform Configuration",
        syncIntervalMinutes: "{value} min",
        fullName: "Full Name",
        emailAddress: "Directory / Contact",
        role: "Platform Status",
        department: "Sync Interval",
        updateProfile: "Update Profile",
        notificationManaged: "Managed via Enterprise Relay Protocol",
        interfaceTheme: "Interface Theme",
        exportFormat: "Default Export Format",
        exportFormatHint: "Exports are generated with the Wayfarer watermark by default.",
        light: "Light",
        dark: "Dark",
        system: "System",
        changePassword: "Change Password",
        lastChanged: "Last changed 42 days ago",
        twoFactor: "Two-Factor Auth",
        twoFactorActive: "Active via Wayfarer Mobile",
        enabled: "Enabled",
        deactivateAccount: "Deactivate Account",
        systemStable: "System Stable: v4.8.2",
        lastLogin: "Last login from London, UK (89.12.110.4)",
        flightStatusUpdates: "Flight Status Updates",
        expenseApprovals: "Expense Approvals",
        travelReminders: "Travel Reminders",
        aiPreprocessTitle: "AI Import Preprocessing",
        aiPreprocessDescription: "Control whether uploaded files can use model-based preprocessing before import.",
        aiPreprocessEnabled: "Enable AI preprocessing",
        aiPreprocessEmailEnabled: "Enable AI email parsing",
        aiPreprocessProvider: "Provider",
        aiPreprocessModel: "Model",
        aiPreprocessApiKey: "API Key",
        aiPreprocessBaseUrl: "Base URL",
        aiPreprocessTimeout: "Timeout (seconds)",
        aiPreprocessSave: "Save AI Configuration",
        aiPreprocessApiKeyPlaceholder: "sk-...",
        aiPreprocessBaseUrlPlaceholder: "Optional custom endpoint",
      },
    },
    "zh-Hans": {
      common: {
        dashboard: "仪表盘",
        stats: "订单统计",
        imports: "导入导出",
        settings: "设置",
        executiveTravel: "行政旅行",
        executiveWayfarer: "行政巡航台",
        language: "语言",
        english: "English",
        simplifiedChinese: "简体中文",
        traditionalChinese: "繁體中文",
        refresh: "刷新",
        process: "处理",
        processing: "处理中...",
        processed: "已处理",
        pending: "待处理",
        completed: "已完成",
        noData: "暂无数据",
        noImportFiles: "暂无导入文件",
        noAccounts: "请先到设置页新增平台账号并配置导入目录，再执行导入。",
        requestFailed: "请求失败",
        requestId: "请求编号",
        uploadFailed: "上传失败",
        createFailed: "创建失败",
        save: "保存",
        active: "已启用",
        inactive: "已停用",
        statusConfirmed: "已确认",
        statusPending: "待处理",
        statusCancelled: "已取消",
        statusCancelling: "取消处理中",
        statusRescheduled: "已改期",
        statusUnknown: "未知",
        awaitingSync: "等待同步",
        live: "运行中",
      },
      dashboardPage: {
        searchPlaceholder: "搜索订单、客户或航班编号...",
        title: "订单总览",
        subtitle: "集中查看各平台旅游订单，实时追踪同步状态、订单变化与历史记录。",
        processedToday: "今日处理量",
        syncStatus: "同步状态",
        dateRange: "2023年10月24日 - 2023年10月31日",
        platformAll: "平台：全部来源",
        exportCsv: "导出 CSV",
        createManual: "新建手工订单",
        tableTime: "订购时间",
        tableDate: "出行日期",
        tableSource: "来源平台",
        tablePlacer: "下单客户",
        tableEmail: "邮箱",
        tablePax: "订单人数",
        tableStatus: "状态",
        bookedAt: "订购时间",
        travelDate: "出行日期",
        orderDetails: "订单详情",
        detailClose: "关闭",
        detailBasic: "基础信息",
        detailCustomer: "客户信息",
        detailProduct: "商品信息",
        detailRaw: "原始资料",
        detailOrderId: "订单编号",
        detailSupplierOrderId: "供应商订单编号",
        detailPlatform: "来源平台",
        detailCustomerName: "下单客户",
        detailPhone: "电话",
        detailEmail: "邮箱",
        detailProductName: "商品名称",
        detailProductCode: "商品编号",
        detailRemarks: "备注",
        detailStatus: "状态",
        detailPax: "订单人数",
        detailAmount: "金额",
        showingOrders: "显示 {range} / 共 {total} 笔订单",
        unnamedCustomer: "未命名客户",
        tbd: "待定",
        platformFilterLabel: "平台",
        allPlatforms: "全部来源",
        accountFilterLabel: "账号",
        allAccounts: "全部账号",
        statusFilterLabel: "订单状态",
        allStatuses: "全部状态",
        noMatchingOrders: "没有符合条件的订单",
        startDate: "开始",
        endDate: "结束",
        dateFilterLabel: "时间范围",
        bookedDateFilterLabel: "订单订购时间",
        travelDateFilterLabel: "订单出行时间",
        exportFileName: "仪表盘订单",
        pageSize: "每页显示",
        pageSummary: "第 {current} / {total} 页",
      },
      importsPage: {
        searchPlaceholder: "搜索订单、批次或文件...",
        title: "订单交换中心",
        subtitle: "管理平台导出文件、同步任务与当前筛选范围统计。",
        viewAuditLog: "查看审计日志",
        uploadTitle: "导入表格文件",
        uploadHintTitle: "点击上传或拖拽文件到此处",
        uploadHintSubtitle: "支持 XLSX、CSV 或 XML，文件大小不超过 25MB",
        recognitionTitle: "识别流程运行中",
        progressLabel: "当前筛选范围统计",
        waitingTask: "等待下一次同步任务执行",
        pendingOrdersTitle: "待处理 / 已接收订单",
        pendingOrdersSubtitle: "实时展示待入库订单、异常和批次处理结果。",
        exportExcel: "导出 Excel",
        tableOrderRef: "订单编号",
        tableFileName: "文件名",
        tableClient: "客户",
        tableDestination: "说明",
        tableValue: "金额",
        tableStatus: "状态",
        exceptionMessage: "异常信息",
        exceptionType: "异常类型",
        exceptionRow: "行号",
        pageSummary: "第 {current} / {total} 页",
        uploadTime: "文件上传时间",
        noTodayIssueFiles: "今天暂无已处理的问题文件",
        noVisibleImportFiles: "当前没有待处理文件，也没有今天的问题文件",
        showingQueue: "当前显示 {shown} / 共 {total} 条记录，可通过筛选查看更具体的范围。",
        validationTitle: "自动校验逻辑",
        validationBody:
          "每一份导入文件都会在入库前执行结构校验，检查必填列、日期格式、文件指纹去重以及订单唯一键一致性，确保平台数据可以稳定落库。",
        activeSchema: "当前模板",
        databaseHealth: "数据库状态",
        operational: "正常",
        uploading: "正在上传 {name}...",
        processReady: "可处理",
        processPending: "待处理",
      },
      statsPage: {
        searchPlaceholder: "搜索订单统计、平台或变更...",
        title: "订单统计概览",
        subtitle: "聚焦订单数量、状态结构和变更历史。",
        exportReport: "导出数据",
        resetFilters: "重置",
        filterRange: "时间范围",
        filterPlatform: "平台",
        filterAccount: "账号",
        allPlatforms: "全部平台",
        allAccounts: "全部账号",
        totalOrders: "订单总数",
        confirmedOrders: "已确认订单",
        cancelledOrders: "已取消订单",
        pendingOrders: "待处理订单",
        changedOrders: "变更记录数",
        uniqueProducts: "产品数",
        orderTrendTitle: "订单数据趋势",
        orderTrendSubtitle: "订单总量、已确认和已取消订单的时间变化。",
        orderLegendTotal: "总量",
        orderLegendConfirmed: "已确认",
        orderLegendCancelled: "已取消",
        orderChangesTitle: "订单变化记录",
        orderChangesSubtitle: "同步过程中最近捕获的状态与字段变化。",
        bookedDateRange: "订单订购时间",
        travelDateRange: "订单出行时间",
        orderChangeType: "变更类型",
        orderChangePlatform: "平台",
        allChangeTypes: "全部类型",
        tablePlatform: "平台",
        tableTime: "时间",
        tableType: "变更类型",
        tableOrderId: "订单编号",
        tableChangeSummary: "修改内容",
        noRecentChanges: "暂无最近变更",
      },
      settingsPage: {
        title: "设置",
        subtitle: "管理平台配置、个人资料和系统偏好。",
        searchPlaceholder: "搜索设置项...",
        notifications: "通知",
        applicationPreferences: "应用偏好",
        accountSecurity: "账户状态",
        addPlatformAccount: "新增平台账号",
        connectedAccounts: "已接入平台",
        editAccount: "编辑",
        deleteAccount: "删除",
        updatePlatformConfig: "更新平台配置",
        cancelEdit: "取消编辑",
        noConnectedAccounts: "暂无平台账号",
        accountNamePlaceholder: "账号名称，例如 KKday 主账号",
        importDirPlaceholder: "导出目录，例如 E:\\project\\travel_in_tw\\sample_data",
        savePlatformConfig: "保存平台配置",
        syncIntervalMinutes: "{value} 分钟",
        fullName: "名称",
        emailAddress: "目录 / 联系方式",
        role: "平台状态",
        department: "同步频率",
        updateProfile: "更新配置",
        notificationManaged: "通知项沿用企业级工作流配置",
        interfaceTheme: "界面主题",
        exportFormat: "默认导出格式",
        exportFormatHint: "导出文件默认保留 Wayfarer 水印样式。",
        light: "浅色",
        dark: "深色",
        system: "跟随系统",
        changePassword: "更新密码",
        lastChanged: "上次修改于 42 天前",
        twoFactor: "双重验证",
        twoFactorActive: "通过 Wayfarer Mobile 启用",
        enabled: "已启用",
        deactivateAccount: "停用账户",
        systemStable: "系统稳定运行：v4.8.2",
        lastLogin: "上次登录地点：英国伦敦 (89.12.110.4)",
        flightStatusUpdates: "航班状态更新",
        expenseApprovals: "费用审批",
        travelReminders: "出行提醒",
      },
    },
    "zh-Hant": {
      common: {
        dashboard: "儀表板",
        stats: "訂單統計",
        imports: "匯入匯出",
        settings: "設定",
        executiveTravel: "行政旅行",
        executiveWayfarer: "行政巡航台",
        language: "語言",
        english: "English",
        simplifiedChinese: "简体中文",
        traditionalChinese: "繁體中文",
        refresh: "重新整理",
        process: "處理",
        processing: "處理中...",
        processed: "已處理",
        pending: "待處理",
        completed: "已完成",
        noData: "暫無資料",
        noImportFiles: "暫無匯入檔案",
        noAccounts: "請先到設定頁新增平台帳號並設定匯入目錄，再執行匯入。",
        requestFailed: "請求失敗",
        requestId: "請求編號",
        uploadFailed: "上傳失敗",
        createFailed: "建立失敗",
        save: "保存",
        active: "已啟用",
        inactive: "已停用",
        statusConfirmed: "已確認",
        statusPending: "待處理",
        statusCancelled: "已取消",
        statusCancelling: "取消處理中",
        statusRescheduled: "已改期",
        statusUnknown: "未知",
        awaitingSync: "等待同步",
        live: "運行中",
      },
      dashboardPage: {
        searchPlaceholder: "搜尋訂單、客戶或航班編號...",
        title: "訂單總覽",
        subtitle: "集中查看各平台旅遊訂單，即時追蹤同步狀態、訂單變更與歷史紀錄。",
        processedToday: "今日處理量",
        syncStatus: "同步狀態",
        dateRange: "2023年10月24日 - 2023年10月31日",
        platformAll: "平台：全部來源",
        exportCsv: "匯出 CSV",
        createManual: "新增手工訂單",
        tableTime: "訂購時間",
        tableDate: "出行日期",
        tableSource: "來源平台",
        tablePlacer: "下單客戶",
        tableEmail: "信箱",
        tablePax: "訂單人數",
        tableStatus: "狀態",
        bookedAt: "訂購時間",
        travelDate: "出行日期",
        orderDetails: "訂單詳情",
        detailClose: "關閉",
        detailBasic: "基本資訊",
        detailCustomer: "客戶資訊",
        detailProduct: "商品資訊",
        detailRaw: "原始資料",
        detailOrderId: "訂單編號",
        detailSupplierOrderId: "供應商訂單編號",
        detailPlatform: "來源平台",
        detailCustomerName: "下單客戶",
        detailPhone: "電話",
        detailEmail: "信箱",
        detailProductName: "商品名稱",
        detailProductCode: "商品編號",
        detailRemarks: "備註",
        detailStatus: "狀態",
        detailPax: "訂單人數",
        detailAmount: "金額",
        showingOrders: "顯示 {range} / 共 {total} 筆訂單",
        unnamedCustomer: "未命名客戶",
        tbd: "待定",
        platformFilterLabel: "平台",
        allPlatforms: "全部來源",
        accountFilterLabel: "帳號",
        allAccounts: "全部帳號",
        statusFilterLabel: "訂單狀態",
        allStatuses: "全部狀態",
        noMatchingOrders: "沒有符合條件的訂單",
        startDate: "開始",
        endDate: "結束",
        dateFilterLabel: "時間範圍",
        bookedDateFilterLabel: "訂單訂購時間",
        travelDateFilterLabel: "訂單出行時間",
        exportFileName: "儀表板訂單",
        pageSize: "每頁顯示",
        pageSummary: "第 {current} / {total} 頁",
      },
      importsPage: {
        searchPlaceholder: "搜尋訂單、批次或檔案...",
        title: "訂單交換中心",
        subtitle: "管理平台匯出檔案、同步任務與入庫進度。",
        viewAuditLog: "查看稽核日誌",
        uploadTitle: "匯入表格檔案",
        uploadHintTitle: "點擊上傳或拖曳檔案到此處",
        uploadHintSubtitle: "支援 XLSX、CSV 或 XML，檔案大小不超過 25MB",
        recognitionTitle: "識別流程運行中",
        progressLabel: "目前篩選範圍統計",
        waitingTask: "等待下一次同步任務執行",
        pendingOrdersTitle: "待處理 / 已接收訂單",
        pendingOrdersSubtitle: "即時展示待入庫訂單、異常與批次處理結果。",
        exportExcel: "匯出 Excel",
        tableOrderRef: "訂單編號",
        tableFileName: "檔名",
        tableClient: "客戶",
        tableDestination: "說明",
        tableValue: "金額",
        tableStatus: "狀態",
        exceptionMessage: "異常資訊",
        exceptionType: "異常類型",
        exceptionRow: "行號",
        pageSummary: "第 {current} / {total} 頁",
        uploadTime: "檔案上傳時間",
        noTodayIssueFiles: "今天暫無已處理的問題檔案",
        noVisibleImportFiles: "目前沒有待處理檔案，也沒有今天的問題檔案",
        showingQueue: "目前顯示 {shown} / 共 {total} 筆紀錄，可透過篩選查看更具體的範圍。",
        validationTitle: "自動校驗邏輯",
        validationBody:
          "每一份匯入檔案都會在入庫前執行結構校驗，檢查必填欄位、日期格式、檔案指紋去重以及訂單唯一鍵一致性，確保平台資料可以穩定入庫。",
        activeSchema: "目前模板",
        databaseHealth: "資料庫狀態",
        operational: "正常",
        uploading: "正在上傳 {name}...",
        processReady: "可處理",
        processPending: "待處理",
      },
      statsPage: {
        searchPlaceholder: "搜尋訂單統計、平台或變更...",
        title: "訂單統計概覽",
        subtitle: "聚焦訂單數量、狀態結構與變更歷史。",
        exportReport: "匯出資料",
        resetFilters: "重設",
        filterRange: "時間範圍",
        filterPlatform: "平台",
        filterAccount: "帳號",
        allPlatforms: "全部平台",
        allAccounts: "全部帳號",
        totalOrders: "訂單總數",
        confirmedOrders: "已確認訂單",
        cancelledOrders: "已取消訂單",
        pendingOrders: "待處理訂單",
        changedOrders: "變更記錄數",
        uniqueProducts: "產品數",
        orderTrendTitle: "訂單資料趨勢",
        orderTrendSubtitle: "訂單總量、已確認與已取消訂單的時間變化。",
        orderLegendTotal: "總量",
        orderLegendConfirmed: "已確認",
        orderLegendCancelled: "已取消",
        orderChangesTitle: "訂單變化記錄",
        orderChangesSubtitle: "同步過程中最近捕獲的狀態與欄位變化。",
        tablePlatform: "平台",
        bookedDateRange: "訂單訂購時間",
        travelDateRange: "訂單出行時間",
        orderChangeType: "變更類型",
        orderChangePlatform: "平台",
        allChangeTypes: "全部類型",
        tableTime: "時間",
        tableType: "變更類型",
        tableOrderId: "訂單編號",
        tablePlatform: "平台",
        tableChangeSummary: "修改內容",
        noRecentChanges: "暫無最近變更",
      },
      settingsPage: {
        title: "設定",
        subtitle: "管理平台配置、個人資料與系統偏好。",
        searchPlaceholder: "搜尋設定項...",
        notifications: "通知",
        applicationPreferences: "應用偏好",
        accountSecurity: "帳戶狀態",
        addPlatformAccount: "新增平台帳號",
        connectedAccounts: "已接入平台",
        editAccount: "編輯",
        deleteAccount: "刪除",
        updatePlatformConfig: "更新平台設定",
        cancelEdit: "取消編輯",
        noConnectedAccounts: "暫無平台帳號",
        accountNamePlaceholder: "帳號名稱，例如 KKday 主帳號",
        importDirPlaceholder: "匯出目錄，例如 E:\\project\\travel_in_tw\\sample_data",
        savePlatformConfig: "保存平台配置",
        syncIntervalMinutes: "{value} 分鐘",
        fullName: "名稱",
        emailAddress: "目錄 / 聯絡方式",
        role: "平台狀態",
        department: "同步頻率",
        updateProfile: "更新配置",
        notificationManaged: "通知項沿用企業級工作流程配置",
        interfaceTheme: "介面主題",
        exportFormat: "預設匯出格式",
        exportFormatHint: "匯出檔案預設保留 Wayfarer 浮水印樣式。",
        light: "淺色",
        dark: "深色",
        system: "跟隨系統",
        changePassword: "更新密碼",
        lastChanged: "上次修改於 42 天前",
        twoFactor: "雙重驗證",
        twoFactorActive: "透過 Wayfarer Mobile 啟用",
        enabled: "已啟用",
        deactivateAccount: "停用帳戶",
        systemStable: "系統穩定運行：v4.8.2",
        lastLogin: "上次登入地點：英國倫敦 (89.12.110.4)",
        flightStatusUpdates: "航班狀態更新",
        expenseApprovals: "費用審批",
        travelReminders: "出行提醒",
      },
    },
  };

  Object.assign(TRANSLATIONS["zh-Hans"].settingsPage, {
    aiPreprocessTitle: "AI 导入预处理",
    aiPreprocessDescription: "控制上传文件是否在导入前使用模型进行预处理。",
    aiPreprocessEnabled: "启用 AI 预处理",
    aiPreprocessEmailEnabled: "启用 AI 邮件解析",
    aiPreprocessProvider: "提供方",
    aiPreprocessModel: "模型",
    aiPreprocessApiKey: "API Key",
    aiPreprocessBaseUrl: "Base URL",
    aiPreprocessTimeout: "超时时间（秒）",
    aiPreprocessSave: "保存 AI 配置",
    aiPreprocessApiKeyPlaceholder: "sk-...",
    aiPreprocessBaseUrlPlaceholder: "可选自定义接口地址",
  });

  Object.assign(TRANSLATIONS["zh-Hant"].settingsPage, {
    aiPreprocessTitle: "AI 匯入預處理",
    aiPreprocessDescription: "控制上傳檔案是否在匯入前使用模型進行預處理。",
    aiPreprocessEnabled: "啟用 AI 預處理",
    aiPreprocessEmailEnabled: "啟用 AI 郵件解析",
    aiPreprocessProvider: "提供方",
    aiPreprocessModel: "模型",
    aiPreprocessApiKey: "API Key",
    aiPreprocessBaseUrl: "Base URL",
    aiPreprocessTimeout: "逾時時間（秒）",
    aiPreprocessSave: "儲存 AI 設定",
    aiPreprocessApiKeyPlaceholder: "sk-...",
    aiPreprocessBaseUrlPlaceholder: "可選自訂介面位址",
  });

  Object.assign(TRANSLATIONS.en.common, {
    imports: "Order Import",
    fulfillment: "Fulfillment Center",
    emailManagement: "Email Management",
  });

  Object.assign(TRANSLATIONS.en.importsPage, {
    searchPlaceholder: "Search import files, queues, or exceptions...",
    title: "Order Import",
    subtitle: "Upload platform order files, review importability, and run synchronization jobs.",
    viewAuditLog: "Import Activity",
    uploadTitle: "Upload Order Files",
    uploadTargetAccount: "Upload Target Account",
    uploadTargetHint: "Uploaded files are saved only to this account.",
    viewAccountScope: "View Account Scope",
    selectedAccountCount: "{count} accounts",
    allAccountsSelected: "All accounts",
    recognitionTitle: "Current Filter Summary",
    lastSync: "Filter Range",
    filesScanned: "Files",
    createdOrders: "New",
    updatedOrders: "Updated",
    exceptionCount: "Exceptions",
    summaryScope: "Scope: selected account and file upload time range.",
    noAccountTask: "No sync task has run for the selected account.",
    allUploadDates: "All upload dates",
    noFilteredData: "No data in the current filter range.",
    pendingOrdersTitle: "Pending Imports / Issue Queue",
    pendingOrdersSubtitle: "Track uploaded files, import exceptions, and the latest received orders.",
    exportExcel: "Refresh Queue",
    tableDestination: "Summary",
    resolveException: "Resolve",
    reopenException: "Reopen",
    exceptionUpdateFailed: "Failed to update exception",
  });

  Object.assign(TRANSLATIONS["zh-Hans"].common, {
    imports: "订单导入",
    fulfillment: "履约中心",
    emailManagement: "邮件管理",
  });

  Object.assign(TRANSLATIONS["zh-Hans"].importsPage, {
    searchPlaceholder: "搜索导入文件、异常或队列...",
    title: "订单导入",
    subtitle: "上传平台订单文件，检查可导入性，并执行同步任务。",
    viewAuditLog: "导入动态",
    uploadTitle: "上传订单文件",
    uploadTargetAccount: "上传目标账号",
    uploadTargetHint: "上传文件只会归属到这个账号。",
    viewAccountScope: "查看账号范围",
    selectedAccountCount: "已选 {count} 个账号",
    allAccountsSelected: "全部账号",
    recognitionTitle: "当前筛选范围统计",
    lastSync: "筛选范围",
    filesScanned: "文件数",
    createdOrders: "新增",
    updatedOrders: "更新",
    exceptionCount: "异常",
    summaryScope: "统计口径：当前选中平台账号 + 文件上传时间范围。",
    noAccountTask: "当前账号还没有执行过同步任务。",
    allUploadDates: "全部文件上传时间",
    noFilteredData: "当前筛选范围内暂无数据。",
    pendingOrdersTitle: "待导入 / 异常队列",
    pendingOrdersSubtitle: "集中查看上传文件、导入异常和最新接收订单。",
    exportExcel: "刷新队列",
    tableDestination: "摘要",
    resolveException: "标记解决",
    reopenException: "重开",
    exceptionUpdateFailed: "更新异常失败",
  });

  Object.assign(TRANSLATIONS["zh-Hant"].common, {
    imports: "訂單匯入",
    fulfillment: "履約中心",
    emailManagement: "郵件管理",
  });

  Object.assign(TRANSLATIONS["zh-Hant"].importsPage, {
    searchPlaceholder: "搜尋匯入檔案、異常或佇列...",
    title: "訂單匯入",
    subtitle: "上傳平台訂單檔案，檢查可匯入性，並執行同步任務。",
    viewAuditLog: "匯入動態",
    uploadTitle: "上傳訂單檔案",
    uploadTargetAccount: "上傳目標帳號",
    uploadTargetHint: "上傳檔案只會歸屬到這個帳號。",
    viewAccountScope: "查看帳號範圍",
    selectedAccountCount: "已選 {count} 個帳號",
    allAccountsSelected: "全部帳號",
    recognitionTitle: "目前篩選範圍統計",
    lastSync: "篩選範圍",
    filesScanned: "檔案數",
    createdOrders: "新增",
    updatedOrders: "更新",
    exceptionCount: "異常",
    summaryScope: "統計口徑：目前選中平台帳號 + 檔案上傳時間範圍。",
    noAccountTask: "目前帳號尚未執行過同步任務。",
    allUploadDates: "全部檔案上傳時間",
    noFilteredData: "目前篩選範圍內暫無資料。",
    pendingOrdersTitle: "待匯入 / 異常佇列",
    pendingOrdersSubtitle: "集中查看上傳檔案、匯入異常與最新接收訂單。",
    exportExcel: "重新整理佇列",
    tableDestination: "摘要",
    resolveException: "標記解決",
    reopenException: "重開",
    exceptionUpdateFailed: "更新異常失敗",
  });

  TRANSLATIONS.en.fulfillmentPage = {
    searchPlaceholder: "Search fulfillment tasks, travelers, or flight numbers...",
    title: "Fulfillment Center",
    subtitle: "Track visa and fast-track orders, verify traveler information, and review execution status.",
    refresh: "Refresh",
    exportCsv: "Export Data",
    exportFileName: "fulfillment-orders",
    kpiAll: "Open Fulfillment Orders",
    kpiAllNote: "Orders that already need execution follow-up.",
    kpiFastTrack: "Fast Track",
    kpiFastTrackNote: "Airport assistance and clearance tasks.",
    kpiVisa: "Visa",
    kpiVisaNote: "Visa issuance and document return workflow.",
    kpiPending: "Pending Action",
    kpiPendingNote: "Rows still waiting for send-out or confirmation.",
    filterKeyword: "Keyword",
    filterKeywordPlaceholder: "Order ID / traveler / flight",
    filterPlatform: "Platform",
    filterType: "Service Type",
    filterStatus: "Fulfillment Status",
    reset: "Reset",
    allPlatforms: "All Platforms",
    allServices: "All Services",
    allStatuses: "All Statuses",
    typeFastTrack: "Fast Track",
    typeVisa: "Visa",
    typeOther: "Other",
    tableTitle: "Fulfillment Queue",
    tableSubtitle: "Orders with traveler, flight, visa, or execution fields already structured in the system.",
    tableOrder: "Order",
    tableService: "Service",
    tableSchedule: "Schedule",
    tableRoute: "Route",
    tableTraveler: "Traveler / Contact",
    tableStatus: "Status",
    tableAction: "Action",
    actionView: "View",
    empty: "No fulfillment orders matched the current filters.",
    pageSummary: "Page {current} of {total}",
    showing: "Showing {range} of {total} fulfillment orders",
    noRoute: "No route info",
    noSchedule: "No schedule",
    noTraveler: "No traveler info",
    noContact: "No contact",
    unknownService: "Unclassified service",
    statusPending: "Pending",
  };

  TRANSLATIONS["zh-Hans"].fulfillmentPage = {
    searchPlaceholder: "搜索履约任务、旅客或航班号...",
    title: "履约中心",
    subtitle: "集中跟进签证与通关订单，核对旅客资料，并查看执行状态。",
    refresh: "刷新",
    kpiAll: "履约订单总数",
    kpiAllNote: "系统中已进入履约阶段的订单。",
    kpiFastTrack: "通关服务",
    kpiFastTrackNote: "机场协助、优速通与快速通关任务。",
    kpiVisa: "签证服务",
    kpiVisaNote: "签证送件、出签与回件流程。",
    kpiPending: "待处理",
    kpiPendingNote: "仍待送件、确认或跟进的记录。",
    filterKeyword: "关键词",
    filterKeywordPlaceholder: "订单号 / 旅客 / 航班",
    filterPlatform: "平台",
    filterType: "服务类型",
    filterStatus: "履约状态",
    reset: "重置",
    allPlatforms: "全部平台",
    allServices: "全部服务",
    allStatuses: "全部状态",
    typeFastTrack: "通关服务",
    typeVisa: "签证服务",
    typeOther: "其他",
    tableTitle: "履约队列",
    tableSubtitle: "展示系统内已结构化的旅客、航班、签证和执行字段。",
    tableOrder: "订单",
    tableService: "服务",
    tableSchedule: "行程 / 生效时间",
    tableRoute: "航线 / 机场",
    tableTraveler: "旅客 / 联系方式",
    tableStatus: "状态",
    tableAction: "操作",
    actionView: "查看",
    empty: "当前筛选条件下没有履约订单。",
    pageSummary: "第 {current} / {total} 页",
    showing: "显示 {range} / 共 {total} 条履约订单",
    noRoute: "暂无航线信息",
    noSchedule: "暂无时间信息",
    noTraveler: "暂无旅客信息",
    noContact: "暂无联系方式",
    unknownService: "未分类服务",
    statusPending: "待处理",
  };

  TRANSLATIONS["zh-Hant"].fulfillmentPage = {
    searchPlaceholder: "搜尋履約任務、旅客或航班號...",
    title: "履約中心",
    subtitle: "集中追蹤簽證與通關訂單，核對旅客資料，並查看執行狀態。",
    refresh: "重新整理",
    kpiAll: "履約訂單總數",
    kpiAllNote: "系統中已進入履約階段的訂單。",
    kpiFastTrack: "通關服務",
    kpiFastTrackNote: "機場協助、優速通與快速通關任務。",
    kpiVisa: "簽證服務",
    kpiVisaNote: "簽證送件、出簽與回件流程。",
    kpiPending: "待處理",
    kpiPendingNote: "仍待送件、確認或跟進的記錄。",
    filterKeyword: "關鍵字",
    filterKeywordPlaceholder: "訂單號 / 旅客 / 航班",
    filterPlatform: "平台",
    filterType: "服務類型",
    filterStatus: "履約狀態",
    reset: "重設",
    allPlatforms: "全部平台",
    allServices: "全部服務",
    allStatuses: "全部狀態",
    typeFastTrack: "通關服務",
    typeVisa: "簽證服務",
    typeOther: "其他",
    tableTitle: "履約佇列",
    tableSubtitle: "展示系統內已結構化的旅客、航班、簽證與執行欄位。",
    tableOrder: "訂單",
    tableService: "服務",
    tableSchedule: "行程 / 生效時間",
    tableRoute: "航線 / 機場",
    tableTraveler: "旅客 / 聯絡方式",
    tableStatus: "狀態",
    tableAction: "操作",
    actionView: "查看",
    empty: "目前篩選條件下沒有履約訂單。",
    pageSummary: "第 {current} / {total} 頁",
    showing: "顯示 {range} / 共 {total} 筆履約訂單",
    noRoute: "暫無航線資訊",
    noSchedule: "暫無時間資訊",
    noTraveler: "暫無旅客資訊",
    noContact: "暫無聯絡方式",
    unknownService: "未分類服務",
    statusPending: "待處理",
  };

  Object.assign(TRANSLATIONS.en.fulfillmentPage, {
    modeCaption: "Service Board",
    modeTitle: "Fulfillment Service Views",
    modeSubtitle: "Switch between airport assistance and visa workflows. The table fields follow the selected mode.",
    modeAll: "All",
    modeFastTrack: "Fast Track",
    modeVisa: "Visa",
    focusPrimary: "Primary Focus",
    focusFields: "Key Fields",
    focusOps: "Operations",
    focusAllPrimary: "Unified fulfillment intake and review",
    focusAllFields: "Order ID, service type, contact, status, route or validity time",
    focusAllOps: "Use one queue entrance, then switch review fields by service type.",
    focusFastPrimary: "Airport handoff and on-site execution",
    focusFastFields: "Order ID, entry/exit, airport, flight, traveler passport name, contact, fulfillment status",
    focusFastOps: "Suitable for supplier handoff, batch submission, and same-day status follow-up.",
    focusVisaPrimary: "Visa and document processing",
    focusVisaFields: "Visa option, validity date, submission date, issuance date, applicant, cost, progress status",
    focusVisaOps: "Suitable for document review, status tracking, and return-file coordination.",
    tableFastTrackTitle: "Airport Assistance Queue",
    tableFastTrackSubtitle: "Focus on priority clearance, VIP fast track, and airport assistance orders.",
    tableVisaTitle: "Visa Processing Queue",
    tableVisaSubtitle: "Focus on e-visa, business visa, and document issuance records.",
    tableFastService: "Fast Track Service",
    tableFastSchedule: "Flight / Time",
    tableFastRoute: "Direction / Airport",
    tableFastTraveler: "Traveler / Contact",
    tableVisaService: "Visa Option",
    tableVisaSchedule: "Validity / Submission",
    tableVisaRoute: "Applicant / Nationality",
    tableVisaTraveler: "Contact / Qty",
    routeDirectionInbound: "Inbound",
    routeDirectionOutbound: "Outbound",
    routeDirectionUnknown: "Direction pending",
    routeAirportPending: "Airport pending",
    timelineBooked: "Booked",
    timelineTravel: "Travel",
    timelineValidFrom: "Valid from",
    timelineSubmission: "Submitted",
    timelineIssued: "Issued",
    visaApplicantFallback: "Applicant pending",
    travelerCountLabel: "{count} pax",
    flightPending: "Flight pending",
    timePending: "Time pending",
    tableFlightDate: "Flight / Flight Date",
    tableDepartureArrival: "Departure / Arrival",
    tableVisaDate: "Validity / Submission",
    tableVisaTimeline: "Issued / Booked",
  });

  Object.assign(TRANSLATIONS["zh-Hans"].fulfillmentPage, {
    exportCsv: "导出数据",
    exportFileName: "履约中心订单",
    modeCaption: "服务看板",
    modeTitle: "履约服务视图",
    modeSubtitle: "在机场通关与签证流程之间切换，表格字段会跟随当前服务模式变化。",
    modeAll: "全部",
    modeFastTrack: "通关服务",
    modeVisa: "签证服务",
    focusPrimary: "核心关注",
    focusFields: "关键字段",
    focusOps: "运营动作",
    focusAllPrimary: "统一履约入口与分流查看",
    focusAllFields: "订单号、服务类型、联系方式、状态，以及航线或生效时间",
    focusAllOps: "先在统一队列收口，再按服务类型切换查看字段。",
    focusFastPrimary: "机场送件与现场执行",
    focusFastFields: "订单号、入/出境、机场、航班、旅客护照名、联系方式、送件状态",
    focusFastOps: "适合供应商送件、批量下发与当天状态跟进。",
    focusVisaPrimary: "签证与证件处理",
    focusVisaFields: "签证方案、生效日、送件日、回件日、申请人、费用、进度状态",
    focusVisaOps: "适合资料审核、签证进度跟踪与回件协调。",
    tableFastTrackTitle: "机场通关队列",
    tableFastTrackSubtitle: "重点查看优先通关、VIP 快通和机场协助类订单。",
    tableVisaTitle: "签证处理队列",
    tableVisaSubtitle: "重点查看电子签、商务签和证件类履约记录。",
    tableFastService: "通关服务",
    tableFastSchedule: "航班 / 时间",
    tableFastRoute: "入出境 / 机场",
    tableFastTraveler: "旅客 / 联系方式",
    tableVisaService: "签证方案",
    tableVisaSchedule: "生效 / 送件",
    tableVisaRoute: "申请人 / 国籍",
    tableVisaTraveler: "联系方式 / 人数",
    routeDirectionInbound: "入境",
    routeDirectionOutbound: "出境",
    routeDirectionUnknown: "待确认方向",
    routeAirportPending: "待补机场",
    timelineBooked: "下单",
    timelineTravel: "出行",
    timelineValidFrom: "生效",
    timelineSubmission: "送件",
    timelineIssued: "回件",
    visaApplicantFallback: "待补申请人",
    travelerCountLabel: "{count} 人",
    flightPending: "待补航班信息",
    timePending: "待补起降时间",
    tableFlightDate: "航班 / 航班日期",
    tableDepartureArrival: "起飞时间 / 落地时间",
    tableVisaDate: "生效日 / 送件日",
    tableVisaTimeline: "回件日 / 下单时间",
  });

  Object.assign(TRANSLATIONS["zh-Hant"].fulfillmentPage, {
    exportCsv: "匯出資料",
    exportFileName: "履約中心訂單",
    modeCaption: "服務看板",
    modeTitle: "履約服務視圖",
    modeSubtitle: "在機場通關與簽證流程之間切換，表格欄位會跟隨目前服務模式變化。",
    modeAll: "全部",
    modeFastTrack: "通關服務",
    modeVisa: "簽證服務",
    focusPrimary: "核心關注",
    focusFields: "關鍵欄位",
    focusOps: "營運動作",
    focusAllPrimary: "統一履約入口與分流查看",
    focusAllFields: "訂單號、服務類型、聯絡方式、狀態，以及航線或生效時間",
    focusAllOps: "先在統一佇列收口，再按服務類型切換檢視欄位。",
    focusFastPrimary: "機場送件與現場執行",
    focusFastFields: "訂單號、入/出境、機場、航班、旅客護照名、聯絡方式、送件狀態",
    focusFastOps: "適合供應商送件、批量下發與當天狀態追蹤。",
    focusVisaPrimary: "簽證與證件處理",
    focusVisaFields: "簽證方案、生效日、送件日、回件日、申請人、費用、進度狀態",
    focusVisaOps: "適合資料審核、簽證進度追蹤與回件協調。",
    tableFastTrackTitle: "機場通關佇列",
    tableFastTrackSubtitle: "重點查看優先通關、VIP 快通與機場協助類訂單。",
    tableVisaTitle: "簽證處理佇列",
    tableVisaSubtitle: "重點查看電子簽、商務簽與證件類履約記錄。",
    tableFastService: "通關服務",
    tableFastSchedule: "航班 / 時間",
    tableFastRoute: "入出境 / 機場",
    tableFastTraveler: "旅客 / 聯絡方式",
    tableVisaService: "簽證方案",
    tableVisaSchedule: "生效 / 送件",
    tableVisaRoute: "申請人 / 國籍",
    tableVisaTraveler: "聯絡方式 / 人數",
    routeDirectionInbound: "入境",
    routeDirectionOutbound: "出境",
    routeDirectionUnknown: "待確認方向",
    routeAirportPending: "待補機場",
    timelineBooked: "下單",
    timelineTravel: "出行",
    timelineValidFrom: "生效",
    timelineSubmission: "送件",
    timelineIssued: "回件",
    visaApplicantFallback: "待補申請人",
    travelerCountLabel: "{count} 人",
    flightPending: "待補航班資訊",
    timePending: "待補起降時間",
    tableFlightDate: "航班 / 航班日期",
    tableDepartureArrival: "起飛時間 / 落地時間",
    tableVisaDate: "生效日 / 送件日",
    tableVisaTimeline: "回件日 / 下單時間",
  });

  Object.assign(TRANSLATIONS.en.fulfillmentPage, {
    filterFlightDate: "Flight Date",
  });

  Object.assign(TRANSLATIONS["zh-Hans"].fulfillmentPage, {
    filterFlightDate: "航班日期",
  });

  Object.assign(TRANSLATIONS["zh-Hant"].fulfillmentPage, {
    filterFlightDate: "航班日期",
  });

  TRANSLATIONS.en.emailPage = {
    title: "Email Management",
    subtitle: "Monitor platform emails, manage events, and send travel reminders.",
    searchPlaceholder: "Search emails...",
    tabInbox: "Inbox",
    tabEvents: "Email Events",
    tabOutbox: "Outbox",
    tabSettings: "Email Settings",
    allAccounts: "All Accounts",
    allPlatforms: "All Platforms",
    allStatus: "All Status",
    allEventTypes: "All Event Types",
    allTypes: "All Types",
    pageSize: "Per Page",
    previousPage: "Previous",
    nextPage: "Next",
    pageSummary: "Showing {start}-{end} of {total}",
    paginationIndicator: "Page {page} / {totalPages}",
    syncNow: "Sync Now",
    syncing: "Syncing...",
    syncSent: "Sync Sent Mail",
    syncingSent: "Syncing Sent Mail...",
      tableReceivedAt: "Received At",
      tableEmailMessageId: "Email ID",
      tableFrom: "From",
    tableSubject: "Subject",
    tablePlatform: "Platform",
    tableStatus: "Status",
    tableEventType: "Event Type",
    tableOrderId: "Order ID",
    tableConfidence: "Confidence",
    tableSummary: "Summary",
    tableActions: "Actions",
    tableSentAt: "Sent At",
    tableTo: "To",
    tableType: "Type",
    tableScheduled: "Scheduled",
    extractedEvent: "Extracted Event",
    noMessages: "No email messages found",
    noEvents: "No email events found",
    noOutboxItems: "No outbox items found",
    noAccounts: "No email accounts configured yet.",
    generateReminders: "Generate Reminders",
    compose: "Compose",
    composeDialogTitle: "Compose Email",
    composeDialogBody: "Create a custom outbound email and keep it in the outbox for tracking.",
    composeAccount: "Sending Account",
    composeTo: "Recipient",
    composeCc: "CC",
    composeSubject: "Subject",
    composeMessage: "Message",
    composeToPlaceholder: "customer@example.com",
    composeCcPlaceholder: "Optional, separate multiple addresses with commas",
    composeSubjectPlaceholder: "Enter email subject",
    composeMessagePlaceholder: "Write the email body...",
    composeSaveDraft: "Save Draft",
    composeSendNow: "Send Now",
    composeValidation: "Sending account, recipient, subject, and message are required.",
    composeDraftSavedTitle: "Draft saved",
    composeDraftSavedBody: "The email has been added to the outbox as a draft.",
    composeSendCompletedTitle: "Email sent",
    composeSendCompletedBody: "The email has been sent and recorded in the outbox.",
    composeSendFailedTitle: "Email not sent",
    composeNoAccountBody: "Configure an email account before composing outbound mail.",
    emailAccounts: "Email Accounts",
    addAccount: "Add Account",
    addEmailAccount: "Add Email Account",
    editAccount: "Edit Account",
    updateEmailAccount: "Update Email Account",
    emailAddress: "Email Address",
    emailPlaceholder: "business@gmail.com",
    displayName: "Display Name",
    displayNamePlaceholder: "Business Mailbox",
    imapHost: "IMAP Host",
    imapPort: "IMAP Port",
    imapUsername: "IMAP Username",
    imapPassword: "IMAP Password (App Password)",
    smtpHost: "SMTP Host",
    smtpPort: "SMTP Port",
    smtpUsername: "SMTP Username",
    smtpPassword: "SMTP Password (App Password)",
    syncInterval: "Sync Interval (minutes)",
    enableSync: "Enable Sync",
    testConnection: "Test Connection",
    saveAccount: "Save Account",
    cancel: "Cancel",
    testingConnection: "Testing connection...",
    connectionSuccessful: "Connection successful.",
    connectionFailedPrefix: "Connection test result: ",
    detailFrom: "From",
    detailReceived: "Received",
    detailPlatform: "Platform",
    detailNoTextContent: "(No text content)",
    syncOn: "Sync On",
    syncOff: "Sync Off",
    lastSync: "Last sync",
    neverSynced: "Never synced",
    approve: "Approve",
    reject: "Reject",
    send: "Send",
    delete: "Delete",
    edit: "Edit",
    statusPending: "Pending",
    statusProcessed: "Processed",
    statusFailed: "Failed",
    statusDraft: "Draft",
    statusQueued: "Queued",
    statusSent: "Sent",
    statusAutoApplied: "Auto Applied",
    statusManualReview: "Manual Review",
    statusRejected: "Rejected",
    typeTravelReminder: "Travel Reminder",
    typeConfirmationRequest: "Confirmation Request",
    typeCustom: "Custom",
    typeMailboxSent: "Mailbox Sent",
    eventTypeOrderChange: "Order Change",
    eventTypeCancellation: "Cancellation",
    eventTypeSupplement: "Supplement",
    eventTypeConfirmation: "Confirmation",
    eventTypeReminder: "Reminder",
    eventTypeOther: "Other",
    allMessageStatus: "All Status",
    allOutboxStatus: "All Status",
    noAccountConfigured: "No email account configured",
    inboxSyncCompleted: "Inbox sync completed: {synced} new, {parsed} parsed, {matched} matched",
    inboxSyncToastTitle: "Inbox sync completed",
    inboxSyncToastBody: "Latest mailbox data has been imported and analyzed.",
    inboxSyncToastSynced: "New",
    inboxSyncToastParsed: "Parsed",
    inboxSyncToastMatched: "Matched",
    outboxSyncCompleted: "Sent mail sync completed: {synced} new records",
    outboxSyncToastTitle: "Sent mail synced",
    outboxSyncToastBody: "Sent mailbox records have been refreshed.",
    outboxSyncToastSynced: "New records",
    reminderConfirmTitle: "Generate travel reminders?",
    reminderConfirmBody: "The system will create reminder emails for upcoming orders using the selected account.",
    reminderConfirmCancel: "Cancel",
    reminderConfirmAction: "Generate",
    reminderGeneratedTitle: "Reminders generated",
    syncFailed: "Sync failed",
    approveFailed: "Approve failed",
    rejectFailed: "Reject failed",
    sendFailed: "Send failed",
    deleteFailed: "Delete failed",
    generateFailed: "Generate failed",
    saveFailed: "Save failed",
    updateFailed: "Update failed",
    accountDeleteFailed: "Delete failed",
    accountDeleteConfirm: "Delete this email account? All associated emails will be removed.",
    outboxDeleteConfirm: "Delete this email?",
    reminderConfirm: "Generate travel reminder emails for upcoming orders?",
    createValidation: "Email address, IMAP password, and SMTP password are required.",
    updateValidation: "Email address is required.",
    accountSaved: "Email account saved.",
    accountUpdated: "Email account updated.",
  };

  TRANSLATIONS["zh-Hans"].emailPage = {
    title: "邮件管理",
    subtitle: "监控平台邮件、管理邮件事件并发送出行提醒。",
    searchPlaceholder: "搜索邮件...",
    tabInbox: "收件箱",
    tabEvents: "邮件事件",
    tabOutbox: "发件箱",
    tabSettings: "邮箱设置",
    allAccounts: "全部账号",
    allPlatforms: "全部平台",
    allStatus: "全部状态",
    allEventTypes: "全部事件类型",
    allTypes: "全部类型",
    pageSize: "每页条数",
    previousPage: "上一页",
    nextPage: "下一页",
    pageSummary: "显示第 {start}-{end} 条，共 {total} 条",
    paginationIndicator: "第 {page} / {totalPages} 页",
    syncNow: "立即同步",
    syncing: "同步中...",
    syncSent: "同步已发送邮件",
    syncingSent: "正在同步已发送邮件...",
      tableReceivedAt: "接收时间",
      tableEmailMessageId: "邮件ID",
      tableFrom: "发件人",
    tableSubject: "主题",
    tablePlatform: "平台",
    tableStatus: "状态",
    tableEventType: "事件类型",
    tableOrderId: "订单号",
    tableConfidence: "置信度",
    tableSummary: "摘要",
    tableActions: "操作",
    tableSentAt: "发送时间",
    tableTo: "收件人",
    tableType: "类型",
    tableScheduled: "计划发送",
    extractedEvent: "提取的事件",
    noMessages: "暂无邮件消息",
    noEvents: "暂无邮件事件",
    noOutboxItems: "暂无发件箱记录",
    noAccounts: "暂无邮箱账号配置。",
    generateReminders: "生成出行提醒",
    compose: "撰写",
    composeDialogTitle: "撰写邮件",
    composeDialogBody: "创建一封自定义外发邮件，并保留在发件箱中便于追踪。",
    composeAccount: "发件账号",
    composeTo: "收件人",
    composeCc: "抄送",
    composeSubject: "主题",
    composeMessage: "正文",
    composeToPlaceholder: "customer@example.com",
    composeCcPlaceholder: "可选，多个地址用逗号分隔",
    composeSubjectPlaceholder: "填写邮件主题",
    composeMessagePlaceholder: "填写邮件正文...",
    composeSaveDraft: "保存草稿",
    composeSendNow: "立即发送",
    composeValidation: "发件账号、收件人、主题和正文不能为空。",
    composeDraftSavedTitle: "草稿已保存",
    composeDraftSavedBody: "邮件已作为草稿加入发件箱。",
    composeSendCompletedTitle: "邮件已发送",
    composeSendCompletedBody: "邮件已完成发送，并记录在发件箱中。",
    composeSendFailedTitle: "邮件未发送",
    composeNoAccountBody: "请先配置邮箱账号，再撰写外发邮件。",
    emailAccounts: "邮箱账号",
    addAccount: "添加账号",
    addEmailAccount: "添加邮箱账号",
    editAccount: "编辑账号",
    updateEmailAccount: "更新邮箱账号",
    emailAddress: "邮箱地址",
    emailPlaceholder: "business@gmail.com",
    displayName: "显示名称",
    displayNamePlaceholder: "业务邮箱",
    imapHost: "IMAP 主机",
    imapPort: "IMAP 端口",
    imapUsername: "IMAP 用户名",
    imapPassword: "IMAP 密码（应用专用密码）",
    smtpHost: "SMTP 主机",
    smtpPort: "SMTP 端口",
    smtpUsername: "SMTP 用户名",
    smtpPassword: "SMTP 密码（应用专用密码）",
    syncInterval: "同步间隔（分钟）",
    enableSync: "启用同步",
    testConnection: "测试连接",
    saveAccount: "保存账号",
    cancel: "取消",
    testingConnection: "正在测试连接...",
    connectionSuccessful: "连接成功。",
    connectionFailedPrefix: "连接测试结果：",
    detailFrom: "发件人",
    detailReceived: "接收时间",
    detailPlatform: "平台",
    detailNoTextContent: "（无正文内容）",
    syncOn: "同步已开启",
    syncOff: "同步已关闭",
    lastSync: "上次同步",
    neverSynced: "尚未同步",
    approve: "批准",
    reject: "驳回",
    send: "发送",
    delete: "删除",
    edit: "编辑",
    statusPending: "待处理",
    statusProcessed: "已处理",
    statusFailed: "失败",
    statusDraft: "草稿",
    statusQueued: "队列中",
    statusSent: "已发送",
    statusAutoApplied: "已自动应用",
    statusManualReview: "待人工审核",
    statusRejected: "已驳回",
    typeTravelReminder: "出行提醒",
    typeConfirmationRequest: "确认请求",
    typeCustom: "自定义",
    typeMailboxSent: "邮箱已发送",
    eventTypeOrderChange: "订单变更",
    eventTypeCancellation: "取消",
    eventTypeSupplement: "补充",
    eventTypeConfirmation: "确认",
    eventTypeReminder: "提醒",
    eventTypeOther: "其他",
    allMessageStatus: "全部状态",
    allOutboxStatus: "全部状态",
    noAccountConfigured: "尚未配置邮箱账号",
    inboxSyncCompleted: "收件箱同步完成：新增 {synced} 封，解析 {parsed} 封，匹配 {matched} 条",
    inboxSyncToastTitle: "收件同步完成",
    inboxSyncToastBody: "最新邮箱数据已完成导入与解析。",
    inboxSyncToastSynced: "新增",
    inboxSyncToastParsed: "解析",
    inboxSyncToastMatched: "匹配",
    outboxSyncCompleted: "已发送邮件同步完成：新增 {synced} 条",
    outboxSyncToastTitle: "已发送邮件同步完成",
    outboxSyncToastBody: "发件箱记录已刷新。",
    outboxSyncToastSynced: "新增记录",
    reminderConfirmTitle: "生成出行提醒？",
    reminderConfirmBody: "系统将使用当前选中账号，为即将出行的订单生成提醒邮件。",
    reminderConfirmCancel: "取消",
    reminderConfirmAction: "生成提醒",
    reminderGeneratedTitle: "出行提醒已生成",
    syncFailed: "同步失败",
    approveFailed: "批准失败",
    rejectFailed: "驳回失败",
    sendFailed: "发送失败",
    deleteFailed: "删除失败",
    generateFailed: "生成失败",
    saveFailed: "保存失败",
    updateFailed: "更新失败",
    accountDeleteFailed: "删除失败",
    accountDeleteConfirm: "确认删除这个邮箱账号吗？相关邮件记录也会一起删除。",
    outboxDeleteConfirm: "确认删除这封邮件吗？",
    reminderConfirm: "确认生成即将出行订单的提醒邮件吗？",
    createValidation: "邮箱地址、IMAP 密码和 SMTP 密码为必填项。",
    updateValidation: "邮箱地址不能为空。",
    accountSaved: "邮箱账号已保存。",
    accountUpdated: "邮箱账号已更新。",
  };

  TRANSLATIONS["zh-Hant"].emailPage = {
    title: "郵件管理",
    subtitle: "監控平台郵件、管理郵件事件並發送出行提醒。",
    searchPlaceholder: "搜尋郵件...",
    tabInbox: "收件匣",
    tabEvents: "郵件事件",
    tabOutbox: "寄件匣",
    tabSettings: "信箱設定",
    allAccounts: "全部帳號",
    allPlatforms: "全部平台",
    allStatus: "全部狀態",
    allEventTypes: "全部事件類型",
    allTypes: "全部類型",
    pageSize: "每頁筆數",
    previousPage: "上一頁",
    nextPage: "下一頁",
    pageSummary: "顯示第 {start}-{end} 筆，共 {total} 筆",
    paginationIndicator: "第 {page} / {totalPages} 頁",
    syncNow: "立即同步",
    syncing: "同步中...",
    syncSent: "同步已發送郵件",
    syncingSent: "正在同步已發送郵件...",
      tableReceivedAt: "接收時間",
      tableEmailMessageId: "郵件ID",
      tableFrom: "寄件人",
    tableSubject: "主旨",
    tablePlatform: "平台",
    tableStatus: "狀態",
    tableEventType: "事件類型",
    tableOrderId: "訂單號",
    tableConfidence: "信心度",
    tableSummary: "摘要",
    tableActions: "操作",
    tableSentAt: "發送時間",
    tableTo: "收件人",
    tableType: "類型",
    tableScheduled: "排程發送",
    extractedEvent: "擷取的事件",
    noMessages: "暫無郵件訊息",
    noEvents: "暫無郵件事件",
    noOutboxItems: "暫無寄件匣記錄",
    noAccounts: "尚未設定信箱帳號。",
    generateReminders: "產生出行提醒",
    compose: "撰寫",
    composeDialogTitle: "撰寫郵件",
    composeDialogBody: "建立一封自訂外發郵件，並保留在寄件匣中便於追蹤。",
    composeAccount: "寄件帳號",
    composeTo: "收件人",
    composeCc: "副本",
    composeSubject: "主旨",
    composeMessage: "內文",
    composeToPlaceholder: "customer@example.com",
    composeCcPlaceholder: "選填，多個地址請用逗號分隔",
    composeSubjectPlaceholder: "填寫郵件主旨",
    composeMessagePlaceholder: "填寫郵件內文...",
    composeSaveDraft: "儲存草稿",
    composeSendNow: "立即發送",
    composeValidation: "寄件帳號、收件人、主旨與內文不得為空。",
    composeDraftSavedTitle: "草稿已儲存",
    composeDraftSavedBody: "郵件已作為草稿加入寄件匣。",
    composeSendCompletedTitle: "郵件已發送",
    composeSendCompletedBody: "郵件已完成發送，並記錄在寄件匣中。",
    composeSendFailedTitle: "郵件未發送",
    composeNoAccountBody: "請先設定信箱帳號，再撰寫外發郵件。",
    emailAccounts: "信箱帳號",
    addAccount: "新增帳號",
    addEmailAccount: "新增信箱帳號",
    editAccount: "編輯帳號",
    updateEmailAccount: "更新信箱帳號",
    emailAddress: "信箱位址",
    emailPlaceholder: "business@gmail.com",
    displayName: "顯示名稱",
    displayNamePlaceholder: "業務信箱",
    imapHost: "IMAP 主機",
    imapPort: "IMAP 連接埠",
    imapUsername: "IMAP 使用者名稱",
    imapPassword: "IMAP 密碼（應用程式專用密碼）",
    smtpHost: "SMTP 主機",
    smtpPort: "SMTP 連接埠",
    smtpUsername: "SMTP 使用者名稱",
    smtpPassword: "SMTP 密碼（應用程式專用密碼）",
    syncInterval: "同步間隔（分鐘）",
    enableSync: "啟用同步",
    testConnection: "測試連線",
    saveAccount: "儲存帳號",
    cancel: "取消",
    testingConnection: "正在測試連線...",
    connectionSuccessful: "連線成功。",
    connectionFailedPrefix: "連線測試結果：",
    detailFrom: "寄件人",
    detailReceived: "接收時間",
    detailPlatform: "平台",
    detailNoTextContent: "（無郵件正文）",
    syncOn: "同步已開啟",
    syncOff: "同步已關閉",
    lastSync: "上次同步",
    neverSynced: "尚未同步",
    approve: "核准",
    reject: "駁回",
    send: "傳送",
    delete: "刪除",
    edit: "編輯",
    statusPending: "待處理",
    statusProcessed: "已處理",
    statusFailed: "失敗",
    statusDraft: "草稿",
    statusQueued: "佇列中",
    statusSent: "已發送",
    statusAutoApplied: "已自動套用",
    statusManualReview: "待人工審核",
    statusRejected: "已駁回",
    typeTravelReminder: "出行提醒",
    typeConfirmationRequest: "確認請求",
    typeCustom: "自訂",
    typeMailboxSent: "信箱已發送",
    eventTypeOrderChange: "訂單變更",
    eventTypeCancellation: "取消",
    eventTypeSupplement: "補充",
    eventTypeConfirmation: "確認",
    eventTypeReminder: "提醒",
    eventTypeOther: "其他",
    allMessageStatus: "全部狀態",
    allOutboxStatus: "全部狀態",
    noAccountConfigured: "尚未設定信箱帳號",
    inboxSyncCompleted: "收件匣同步完成：新增 {synced} 封，解析 {parsed} 封，匹配 {matched} 筆",
    inboxSyncToastTitle: "收件同步完成",
    inboxSyncToastBody: "最新信箱資料已完成匯入與解析。",
    inboxSyncToastSynced: "新增",
    inboxSyncToastParsed: "解析",
    inboxSyncToastMatched: "匹配",
    outboxSyncCompleted: "已發送郵件同步完成：新增 {synced} 筆",
    outboxSyncToastTitle: "已發送郵件同步完成",
    outboxSyncToastBody: "寄件匣記錄已重新整理。",
    outboxSyncToastSynced: "新增記錄",
    reminderConfirmTitle: "產生出行提醒？",
    reminderConfirmBody: "系統將使用目前選中帳號，為即將出行的訂單產生提醒郵件。",
    reminderConfirmCancel: "取消",
    reminderConfirmAction: "產生提醒",
    reminderGeneratedTitle: "出行提醒已產生",
    syncFailed: "同步失敗",
    approveFailed: "核准失敗",
    rejectFailed: "駁回失敗",
    sendFailed: "發送失敗",
    deleteFailed: "刪除失敗",
    generateFailed: "產生失敗",
    saveFailed: "儲存失敗",
    updateFailed: "更新失敗",
    accountDeleteFailed: "刪除失敗",
    accountDeleteConfirm: "確認刪除此信箱帳號嗎？相關郵件記錄也會一起刪除。",
    outboxDeleteConfirm: "確認刪除這封郵件嗎？",
    reminderConfirm: "確認產生即將出行訂單的提醒郵件嗎？",
    createValidation: "信箱位址、IMAP 密碼與 SMTP 密碼為必填項。",
    updateValidation: "信箱位址不得為空。",
    accountSaved: "信箱帳號已儲存。",
    accountUpdated: "信箱帳號已更新。",
  };

  function qs(selector, root) {
    return (root || document).querySelector(selector);
  }

  function qsa(selector, root) {
    return Array.from((root || document).querySelectorAll(selector));
  }

  function addClasses(node, ...classNames) {
    if (!node) {
      return;
    }
    classNames
      .flatMap((value) => String(value || "").split(/\s+/))
      .filter(Boolean)
      .forEach((className) => node.classList.add(className));
  }

  function removeClasses(node, ...classNames) {
    if (!node) {
      return;
    }
    classNames
      .flatMap((value) => String(value || "").split(/\s+/))
      .filter(Boolean)
      .forEach((className) => node.classList.remove(className));
  }

  function getEnterprisePageKey() {
    const pageName = (location.pathname.split("/").pop() || "").replace(".html", "");
    const allowedPages = new Set([
      "import-export",
      "fulfillment-center",
      "order-stats",
      "email-management",
      "settings",
    ]);
    return allowedPages.has(pageName) ? pageName : "";
  }

  function applyEnterprisePageSkin(scope = document) {
    const pageKey = getEnterprisePageKey();
    if (!pageKey || !document.body) {
      return;
    }

    addClasses(document.body, "stitch-ant-page", `stitch-ant-${pageKey}`);

    const main = document.querySelector("main");
    if (!main) {
      return;
    }

    const pageTitle = main.querySelector("h2");
    if (pageTitle) {
      addClasses(pageTitle.closest("section") || pageTitle.parentElement, "stitch-ui-page-hero");
    }

    qsa("[data-fulfillment-filters], [data-order-stats-filters], [data-email-filter-panel]", main)
      .forEach((panel) => addClasses(panel, "stitch-ui-filter-panel"));

    qsa("table", scope).forEach((table) => {
      if (!main.contains(table)) {
        return;
      }
      addClasses(table, "stitch-ui-table");
      const shell = table.closest(".overflow-x-auto, .max-h-\\[340px\\], .rounded-xl") || table.parentElement;
      if (shell && shell !== main) {
        addClasses(shell, "stitch-ui-table-shell");
      }
    });

    qsa(".rounded-xl", scope).forEach((node) => {
      if (
        !main.contains(node)
        || node.matches("button, input, select, textarea, img, span")
        || node.closest(".stitch-ui-table-shell")
        || node.closest(".stitch-ui-page-size")
      ) {
        return;
      }

      addClasses(node, "stitch-ui-card");
      const hasClass = (className) => node.classList.contains(className);
      if (hasClass("bg-primary")) {
        addClasses(node, "stitch-ui-card-primary");
      } else if (hasClass("bg-surface-container-low") || hasClass("bg-surface-container-highest")) {
        addClasses(node, "stitch-ui-card-muted");
      }
    });

    qsa("[data-kpi-value], [data-fulfillment-kpi-value]", scope).forEach((metric) => {
      const card = metric.closest("article, section, div");
      if (card && main.contains(card)) {
        if (metric.matches("[data-fulfillment-kpi-value]") && card.classList.contains("fulfillment-kpi-value-ring")) {
          return;
        }
        addClasses(card, "stitch-ui-metric-card");
      }
    });

    qsa("[data-fulfillment-pagination], [data-email-filter-page-size], #email-page-summary, #event-page-summary, #outbox-page-summary", scope)
      .forEach((node) => {
        const cluster = node.closest(".rounded-xl, .stitch-ui-pagination, div");
        if (cluster && main.contains(cluster)) {
          addClasses(cluster, "stitch-ui-control-cluster");
        }
      });
  }

  function applyButtonTone(button, tone = "default", options = {}) {
    if (!button) {
      return;
    }
    const { small = false, iconOnly = false } = options;
    addClasses(button, "stitch-ui-btn");
    removeClasses(
      button,
      "stitch-ui-btn-primary",
      "stitch-ui-btn-default",
      "stitch-ui-btn-text",
      "stitch-ui-btn-danger",
      "stitch-ui-btn-icon",
      "stitch-ui-btn-sm",
    );
    if (tone === "primary") {
      addClasses(button, "stitch-ui-btn-primary");
    } else if (tone === "text") {
      addClasses(button, "stitch-ui-btn-text");
    } else if (tone === "danger") {
      addClasses(button, "stitch-ui-btn-danger");
    } else {
      addClasses(button, "stitch-ui-btn-default");
    }
    if (small) {
      addClasses(button, "stitch-ui-btn-sm");
    }
    if (iconOnly) {
      addClasses(button, "stitch-ui-btn-icon");
    }
  }

  function isIconOnlyButton(button) {
    if (!button) {
      return false;
    }
    if (button.classList.contains("material-symbols-outlined")) {
      return true;
    }
    if (button.children.length !== 1) {
      return false;
    }
    const child = button.firstElementChild;
    if (!child || !child.classList.contains("material-symbols-outlined")) {
      return false;
    }
    return !Array.from(button.childNodes).some((node) => node.nodeType === Node.TEXT_NODE && node.textContent.trim());
  }

  function applyEnterpriseComponentSkin(root = document) {
    const scope = root || document;

    applyEnterprisePageSkin(scope);

    const importToolbar = document.getElementById("stitch-import-controls");
    if (importToolbar && (scope === document || importToolbar === scope || importToolbar.contains(scope))) {
      addClasses(importToolbar, "stitch-ui-import-toolbar");
    }

    const fulfillmentFilters = document.querySelector("[data-fulfillment-filters]");
    if (fulfillmentFilters && (scope === document || fulfillmentFilters === scope || fulfillmentFilters.contains(scope))) {
      addClasses(fulfillmentFilters, "stitch-ui-fulfillment-filters");
      qsa("[data-fulfillment-filter-group]", fulfillmentFilters).forEach((group) => {
        addClasses(group, "stitch-ui-fulfillment-filter-group");
      });
      qsa("[data-fulfillment-search-shell]", fulfillmentFilters).forEach((shell) => {
        addClasses(shell, "stitch-ui-search-shell", "stitch-ui-fulfillment-search-shell");
      });
    }

    qsa('input[type="checkbox"]', scope).forEach((field) => {
      addClasses(field, "stitch-ui-check");
    });

    qsa('input[type="radio"]', scope).forEach((field) => {
      addClasses(field, "stitch-ui-radio");
    });

    qsa(
      'input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]):not([type="range"]), select, textarea',
      scope,
    ).forEach((field) => {
      const fieldId = field.id || "";
      if (["stitch-dashboard-page-size", "email-page-size", "event-page-size", "outbox-page-size"].includes(fieldId)) {
        addClasses(field, "stitch-ui-page-size-select");
        addClasses(field.closest("label") || field.closest("span") || field.parentElement, "stitch-ui-page-size");
        return;
      }
      addClasses(field, "stitch-ui-field");
      if (field.closest("[data-fulfillment-filters]")) {
        addClasses(field, "stitch-ui-fulfillment-field");
      }
      if (fieldId === "fulfillment-keyword-filter") {
        addClasses(field, "stitch-ui-field-search");
      }
      if (fieldId === "stitch-account-select") {
        addClasses(field, "stitch-ui-import-toolbar-field");
      }
      if (field.closest(".stitch-ui-filter-shell")) {
        addClasses(field, "stitch-ui-field-inline");
      }
      const placeholder = field.getAttribute("placeholder") || "";
      if (field.type === "search" || /search/i.test(placeholder)) {
        addClasses(field, "stitch-ui-field-search");
      }
    });

    const emailTabs = qsa(".email-tab-btn", scope);
    if (emailTabs.length) {
      addClasses(emailTabs[0].parentElement, "stitch-ui-tabs");
      emailTabs.forEach((button) => {
        addClasses(button, "stitch-ui-tab");
        button.classList.toggle("is-active", button.classList.contains("text-primary"));
      });
    }

    const segmentedButtons = qsa("[data-fulfillment-mode]", scope);
    if (segmentedButtons.length) {
      addClasses(segmentedButtons[0].parentElement, "stitch-ui-segmented");
      segmentedButtons.forEach((button) => {
        addClasses(button, "stitch-ui-segment");
        button.classList.toggle("is-active", /\bbg-primary\b/.test(button.className));
      });
    }

    if (location.pathname.endsWith("/settings.html")) {
      qsa("section .grid.grid-cols-3.gap-2 > button", scope).forEach((button) => {
        applyButtonTone(button, "default");
        addClasses(button, "stitch-ui-theme-option");
        button.classList.toggle("is-active", /\bborder-primary\b/.test(button.className));
      });
    }

    qsa("div.w-10.h-5.rounded-full.relative.cursor-pointer", scope).forEach((toggle) => {
      addClasses(toggle, "stitch-ui-switch");
      toggle.classList.toggle("is-on", /\bbg-primary\b/.test(toggle.className));
      const thumb = toggle.firstElementChild;
      if (thumb) {
        addClasses(thumb, "stitch-ui-switch-thumb");
      }
    });

    qsa("span", scope).forEach((tag) => {
      const className = tag.className || "";
      if (
        !((/(rounded-full|inline-block rounded)/.test(className))
          && (/(px-2 py-0\.5|px-3 py-1|text-\[10px\]|text-xs)/.test(className)))
        || /material-symbols-outlined/.test(className)
        || tag.closest(".stitch-ui-page-size")
      ) {
        return;
      }
      addClasses(tag, "stitch-ui-tag");
      if (/bg-green|bg-tertiary/.test(className)) {
        addClasses(tag, "stitch-ui-tag-success");
      } else if (/bg-yellow|bg-amber/.test(className)) {
        addClasses(tag, "stitch-ui-tag-warning");
      } else if (/bg-red|bg-error/.test(className)) {
        addClasses(tag, "stitch-ui-tag-error");
      } else if (/bg-blue|bg-secondary/.test(className)) {
        addClasses(tag, "stitch-ui-tag-processing");
      } else {
        addClasses(tag, "stitch-ui-tag-neutral");
      }
    });

    qsa("[data-email-page-size-label], [data-email-event-page-size-label], [data-email-outbox-page-size-label]", scope)
      .forEach((label) => {
        addClasses(label.parentElement, "stitch-ui-page-size");
      });

    qsa("button", scope).forEach((button) => {
      if (
        button.matches("[data-email-detail-backdrop], .email-tab-btn, [data-fulfillment-mode]")
        || button.classList.contains("stitch-ui-chip")
        || button.classList.contains("stitch-ui-import-action")
        || button.classList.contains("stitch-ui-pagination-item")
        || button.classList.contains("stitch-ui-theme-option")
      ) {
        return;
      }
      const className = button.className || "";
      const textContent = button.textContent.trim().toLowerCase();
      const datasetKeys = Object.keys(button.dataset || {});
      const iconOnly = isIconOnlyButton(button);
      const small = button.matches(
        "[data-dashboard-prev], [data-dashboard-next], [data-import-prev], [data-import-next], [data-fulfillment-prev], [data-fulfillment-next], #email-prev-page, #email-next-page, #event-prev-page, #event-next-page, #outbox-prev-page, #outbox-next-page, [data-dashboard-page], [data-import-page], [data-fulfillment-page]",
      ) || /text-xs/.test(className);
      let tone = "default";

      if (
        /text-red|border-red|deactivate/.test(className)
        || /delete|reject|deactivate/.test(textContent)
        || datasetKeys.some((key) => /delete|reject/.test(key))
      ) {
        tone = "danger";
      } else if (
        button.matches(
          "[data-fulfillment-refresh], [data-fulfillment-export], [data-stats-export], #email-sync-btn, #compose-email-btn, #add-email-account-btn, #account-save-btn, #platform-account-form button:not([type='button']), #user-access-form button:not([type='button']), #ai-preprocess-form button:not([type='button'])",
        )
        || /bg-gradient-to-r|bg-primary/.test(className)
      ) {
        tone = "primary";
      } else if (
        datasetKeys.some((key) => /approve|sendOutbox|editAccount|userEdit|accountEdit/.test(key))
      ) {
        tone = "default";
      } else if (
        button.matches(
          "#outbox-sync-btn, #generate-reminders-btn, #account-test-btn, #account-cancel-btn, #fulfillment-reset, #platform-account-cancel, #user-access-cancel, #stitch-refresh-imports",
        )
        || /border-outline-variant/.test(className)
      ) {
        tone = "default";
      } else if (
        /hover:underline|text-primary/.test(className)
        || datasetKeys.some((key) => /approve|send|edit/.test(key))
      ) {
        tone = "text";
      }

      applyButtonTone(button, tone, { small, iconOnly });
      if (button.id === "stitch-refresh-imports") {
        addClasses(button, "stitch-ui-import-toolbar-button");
      }
    });
  }

  function getLanguage() {
    const stored = localStorage.getItem(LANGUAGE_KEY);
    if (stored === "en" || stored === "zh-Hans" || stored === "zh-Hant") {
      return stored;
    }
    if (stored === "zh") {
      return "zh-Hans";
    }
    const browserLanguage = navigator.language.toLowerCase();
    if (browserLanguage.startsWith("zh")) {
      if (browserLanguage.includes("tw") || browserLanguage.includes("hk") || browserLanguage.includes("mo")) {
        return "zh-Hant";
      }
      return "zh-Hans";
    }
    return "en";
  }

  function getSettingsPreferences() {
    const defaults = {
      theme: "system",
      exportFormat: "xlsx",
      notifications: {
        flights: true,
        approvals: true,
        reminders: false,
      },
    };

    try {
      const raw = localStorage.getItem(SETTINGS_PREFERENCES_KEY);
      if (!raw) {
        return defaults;
      }
      const parsed = JSON.parse(raw);
      const notifications = parsed?.notifications || {};
      return {
        theme: ["light", "dark", "system"].includes(parsed?.theme) ? parsed.theme : defaults.theme,
        exportFormat: ["pdf", "xlsx", "json"].includes(parsed?.exportFormat) ? parsed.exportFormat : defaults.exportFormat,
        notifications: {
          flights: typeof notifications.flights === "boolean" ? notifications.flights : defaults.notifications.flights,
          approvals: typeof notifications.approvals === "boolean" ? notifications.approvals : defaults.notifications.approvals,
          reminders: typeof notifications.reminders === "boolean" ? notifications.reminders : defaults.notifications.reminders,
        },
      };
    } catch (error) {
      console.error(error);
      return defaults;
    }
  }

  function saveSettingsPreferences(preferences) {
    localStorage.setItem(SETTINGS_PREFERENCES_KEY, JSON.stringify(preferences));
  }

  function resolveThemePreference(themePreference) {
    if (themePreference === "dark") {
      return "dark";
    }
    if (themePreference === "light") {
      return "light";
    }
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyThemePreference(themePreference) {
    const resolvedTheme = resolveThemePreference(themePreference);
    document.documentElement.classList.remove("light", "dark");
    document.documentElement.classList.add(resolvedTheme);
    document.documentElement.setAttribute("data-theme-preference", themePreference || "system");
  }

  let currentLanguage = getLanguage();
  let currentUser = null;
  applyThemePreference(getSettingsPreferences().theme);
  if (window.matchMedia) {
    const colorSchemeQuery = window.matchMedia("(prefers-color-scheme: dark)");
    const handleColorSchemeChange = () => {
      const preferences = getSettingsPreferences();
      if (preferences.theme === "system") {
        applyThemePreference("system");
      }
    };
    if (typeof colorSchemeQuery.addEventListener === "function") {
      colorSchemeQuery.addEventListener("change", handleColorSchemeChange);
    } else if (typeof colorSchemeQuery.addListener === "function") {
      colorSchemeQuery.addListener(handleColorSchemeChange);
    }
  }
  const PAGE_PERMISSION_BY_PATH = [
    { suffix: "/dashboard.html", permission: "dashboard.view" },
    { suffix: "/import-export.html", permission: "imports.manage" },
    { suffix: "/fulfillment-center.html", permission: "fulfillment.view" },
    { suffix: "/order-stats.html", permission: "stats.view" },
    { suffix: "/email-management.html", permission: "email.manage" },
    { suffix: "/settings.html", permission: "settings.view" },
  ];

  function getAuthToken() {
    return localStorage.getItem(AUTH_TOKEN_KEY);
  }

  function setAuthToken(token) {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
  }

  function clearAuthToken() {
    localStorage.removeItem(AUTH_TOKEN_KEY);
    currentUser = null;
  }

  function getUserPermissions(user = currentUser) {
    if (!user || !Array.isArray(user.permissions)) {
      return [];
    }
    return user.permissions;
  }

  function hasPermission(permission, user = currentUser) {
    return getUserPermissions(user).includes(permission);
  }

  function getRoleLabel(role) {
    const normalized = String(role || "").toLowerCase();
    if (currentLanguage === "en") {
      if (normalized === "admin") return "Administrator";
      if (normalized === "operator") return "Operator";
      if (normalized === "vendor") return "Vendor";
      return normalized || "User";
    }
    if (normalized === "admin") return "管理员";
    if (normalized === "operator") return "运营人员";
    if (normalized === "vendor") return "供应商";
    return normalized || "用户";
  }

  function getRequiredPermissionForPath(pathname = location.pathname) {
    const matched = PAGE_PERMISSION_BY_PATH.find((item) => pathname.endsWith(item.suffix));
    return matched?.permission || null;
  }

  function getFirstAllowedPath(user = currentUser) {
    const matched = PAGE_PERMISSION_BY_PATH.find((item) => hasPermission(item.permission, user));
    return matched?.suffix ? `/stitch/${matched.suffix.split("/").pop()}` : "/stitch/dashboard.html";
  }

  function ensurePageAccess(user = currentUser) {
    const permission = getRequiredPermissionForPath();
    if (!permission || hasPermission(permission, user)) {
      return true;
    }
    window.location.replace(getFirstAllowedPath(user));
    return false;
  }

  function applyNavPermissions(user = currentUser) {
    const navLinks = qsa("aside nav a, nav.flex-col a");
    const permissionOrder = [
      "dashboard.view",
      "imports.manage",
      "fulfillment.view",
      "stats.view",
      "email.manage",
      "settings.view",
    ];
    navLinks.forEach((link, index) => {
      const permission = permissionOrder[index];
      if (!permission) {
        return;
      }
      const allowed = hasPermission(permission, user);
      link.classList.toggle("hidden", !allowed);
    });
  }

  function redirectToLogin() {
    if (location.pathname.endsWith("/login.html")) {
      return;
    }
    const redirect = encodeURIComponent(`${location.pathname}${location.search}${location.hash}`);
    window.location.replace(`${LOGIN_PAGE}?redirect=${redirect}`);
  }

  function getCurrentLocale() {
    if (currentLanguage === "zh-Hant") {
      return "zh-TW";
    }
    if (currentLanguage === "zh-Hans") {
      return "zh-CN";
    }
    return "en-US";
  }

  function getDocumentLanguageTag() {
    if (currentLanguage === "zh-Hant") {
      return "zh-Hant";
    }
    if (currentLanguage === "zh-Hans") {
      return "zh-Hans";
    }
    return "en";
  }

  function markAppReady() {
    document.documentElement.setAttribute("data-stitch-ready", "true");
  }

  function isChineseLanguage() {
    return currentLanguage === "zh-Hans" || currentLanguage === "zh-Hant";
  }

  function translate(path, params) {
    const segments = path.split(".");
    let value = TRANSLATIONS[currentLanguage];
    for (const segment of segments) {
      value = value?.[segment];
    }
    if (typeof value !== "string" && currentLanguage !== "en") {
      value = TRANSLATIONS.en;
      for (const segment of segments) {
        value = value?.[segment];
      }
    }
    if (typeof value !== "string") {
      return path;
    }
    if (!params) {
      return value;
    }
    return Object.entries(params).reduce(
      (output, [key, replacement]) => output.replaceAll(`{${key}}`, String(replacement)),
      value,
    );
  }

  function formatDateTime(value) {
    if (!value) return translate("common.noData");
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return value;
    return new Intl.DateTimeFormat(getCurrentLocale(), {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  }

  function formatTravelDate(value) {
    if (!value) return translate("dashboardPage.tbd");
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return value;
    return new Intl.DateTimeFormat(getCurrentLocale(), {
      month: isChineseLanguage() ? "numeric" : "short",
      day: "2-digit",
      year: "numeric",
    }).format(date);
  }

  function formatBytes(sizeBytes) {
    if (!sizeBytes && sizeBytes !== 0) return "-";
    if (sizeBytes < 1024) return `${sizeBytes} B`;
    if (sizeBytes < 1024 * 1024) return `${(sizeBytes / 1024).toFixed(1)} KB`;
    return `${(sizeBytes / (1024 * 1024)).toFixed(1)} MB`;
  }

  function formatCurrency(amount, currency) {
    if (amount === null || amount === undefined || amount === "") {
      return "-";
    }
    const numeric = Number(amount);
    if (Number.isNaN(numeric)) {
      return String(amount);
    }
    try {
      return new Intl.NumberFormat(getCurrentLocale(), {
        style: "currency",
        currency: currency || "TWD",
        maximumFractionDigits: 2,
      }).format(numeric);
    } catch {
      return `${numeric.toFixed(2)} ${currency || "TWD"}`;
    }
  }

  function escapeCsvValue(value) {
    const normalized = value === null || value === undefined ? "" : String(value);
    return `"${normalized.replaceAll('"', '""')}"`;
  }

  function createRequestError(message, status, requestId, payload) {
    const error = new Error(message || translate("common.requestFailed"));
    error.status = status;
    error.requestId = requestId || "";
    error.payload = payload || null;
    return error;
  }

  function formatRequestError(error, fallbackMessage) {
    const baseMessage = error instanceof Error && error.message
      ? error.message
      : fallbackMessage;
    const requestId = error && typeof error === "object" && "requestId" in error
      ? error.requestId
      : "";
    if (!requestId) {
      return baseMessage;
    }
    return `${baseMessage}\n${translate("common.requestId")}: ${requestId}`;
  }

  async function api(path, options = {}) {
    const { skipAuthRedirect = false, headers, ...restOptions } = options;
    const requestHeaders = new Headers(headers || {});
    const token = getAuthToken();
    if (token && !requestHeaders.has("Authorization")) {
      requestHeaders.set("Authorization", `Bearer ${token}`);
    }

    const response = await fetch(`${API_BASE}${path}`, {
      ...restOptions,
      headers: requestHeaders,
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      const requestId = data?.request_id || response.headers.get("X-Request-ID") || "";
      const error = createRequestError(data.detail, response.status, requestId, data);
      if (response.status === 401 && !skipAuthRedirect) {
        clearAuthToken();
        redirectToLogin();
      }
      throw error;
    }
    if (response.status === 204) {
      return null;
    }
    return response.json();
  }

  function setText(selector, text, root) {
    const node = qs(selector, root);
    if (node) {
      node.textContent = text;
    }
  }

  function setPlaceholder(selector, text, root) {
    const node = qs(selector, root);
    if (node) {
      node.setAttribute("placeholder", text);
    }
  }

  function getHeaderControlsAnchor() {
    return qs("[data-header-controls-anchor]") || qsa("header .flex.items-center.gap-6")[0];
  }

  function injectLanguageSwitcher() {
    const headerControls = getHeaderControlsAnchor();
    if (!headerControls) {
      return;
    }

    let wrapper = document.getElementById("stitch-language-switcher");
    if (!wrapper) {
      wrapper = document.createElement("div");
      wrapper.id = "stitch-language-switcher";
      wrapper.className = "flex items-center gap-2";
      wrapper.innerHTML = `
        <span class="text-xs font-semibold text-slate-500" data-i18n-role="language-label"></span>
        <select class="bg-surface-container-lowest text-on-surface px-3 py-2 rounded-md text-xs font-semibold border border-outline-variant/20 focus:ring-2 focus:ring-primary/20">
          <option value="zh-Hans">简体中文</option>
          <option value="zh-Hant">繁體中文</option>
          <option value="en">English</option>
        </select>
      `;

      const divider = headerControls.querySelector(".h-8.w-\\[1px\\]");
      if (divider) {
        headerControls.insertBefore(wrapper, divider);
      } else {
        headerControls.prepend(wrapper);
      }

      const select = qs("select", wrapper);
      if (select) {
        select.addEventListener("change", async (event) => {
          currentLanguage = event.target.value;
          localStorage.setItem(LANGUAGE_KEY, currentLanguage);
          document.documentElement.lang = getDocumentLanguageTag();
          await renderCurrentPage();
        });
      }
    }

    setText('[data-i18n-role="language-label"]', translate("common.language"), wrapper);
    const select = qs("select", wrapper);
    if (select) {
      const options = [
        { value: "zh-Hans", label: translate("common.simplifiedChinese") },
        { value: "zh-Hant", label: translate("common.traditionalChinese") },
        { value: "en", label: translate("common.english") },
      ];
      select.innerHTML = options
        .map((option) => `<option value="${option.value}">${option.label}</option>`)
        .join("");
      select.value = currentLanguage;
    }
  }

  function injectAuthControls(user) {
    const sidebar = qs("aside.stitch-shell-sidenav") || qs("aside");
    if (!sidebar || !user) {
      return;
    }

    const headerWrapper = document.getElementById("stitch-auth-controls");
    if (headerWrapper) {
      headerWrapper.remove();
    }

    let wrapper = document.getElementById("stitch-auth-controls");
    if (!wrapper) {
      wrapper = document.createElement("div");
      wrapper.id = "stitch-auth-controls";
      wrapper.className = "stitch-auth-controls";
      wrapper.innerHTML = `
        <div class="stitch-auth-main">
          <div class="stitch-auth-copy">
            <span class="stitch-auth-user" tabindex="0" data-role="auth-user"></span>
            <span class="stitch-auth-role" data-role="auth-role"></span>
          </div>
          <button type="button" class="stitch-auth-logout" data-role="auth-logout"></button>
        </div>
      `;

      qsa(":scope > .mt-auto", sidebar).forEach((node) => node.remove());
      sidebar.appendChild(wrapper);

      const logoutButton = qs('[data-role="auth-logout"]', wrapper);
      if (logoutButton) {
        logoutButton.addEventListener("click", async () => {
          try {
            await api("/auth/logout", { method: "POST", skipAuthRedirect: true });
          } catch (error) {
            console.error(error);
          }
          clearAuthToken();
          redirectToLogin();
        });
      }
    }

    const userLabel = user.username || user.full_name || "";
    const roleLabel = getRoleLabel(user.role);
    const userNode = qs('[data-role="auth-user"]', wrapper);
    if (userNode) {
      userNode.textContent = userLabel;
      userNode.dataset.tooltip = roleLabel;
      userNode.title = roleLabel;
      userNode.setAttribute("aria-label", `${userLabel} · ${roleLabel}`);
    }
    setText('[data-role="auth-role"]', roleLabel, wrapper);
    setText('[data-role="auth-logout"]', currentLanguage === "en" ? "Logout" : "退出登录", wrapper);
  }

  function applyAuthenticatedShell(user) {
    if (!user) {
      return;
    }

    applyNavPermissions(user);
    injectAuthControls(user);
  }

  async function ensureAuthenticated() {
    if (!getAuthToken()) {
      redirectToLogin();
      return null;
    }

    try {
      currentUser = await api("/auth/me", { skipAuthRedirect: true });
      return currentUser;
    } catch (error) {
      clearAuthToken();
      redirectToLogin();
      return null;
    }
  }

  function applyShellTranslations() {
    document.documentElement.lang = getDocumentLanguageTag();

    const navLinks = qsa("aside nav a, nav.flex-col a");
    if (navLinks[0]) navLinks[0].lastElementChild.textContent = translate("common.dashboard");
    if (navLinks[1]) navLinks[1].lastElementChild.textContent = translate("common.imports");
    if (navLinks[2]) navLinks[2].lastElementChild.textContent = translate("common.fulfillment");
    if (navLinks[3]) navLinks[3].lastElementChild.textContent = translate("common.stats");
    if (navLinks[4]) navLinks[4].lastElementChild.textContent = translate("common.emailManagement");
    if (navLinks[5]) navLinks[5].lastElementChild.textContent = translate("common.settings");

    const brandSubtitle = qsa("aside p, nav p").find((node) =>
      node.textContent?.trim().includes("Executive Travel"),
    );
    if (brandSubtitle) {
      brandSubtitle.textContent = translate("common.executiveTravel");
    }

    qsa("header span, header p").forEach((node) => {
      const text = node.textContent?.trim() || "";
      if (
        text === "Executive Wayfarer" ||
        text === "行政巡航台" ||
        text.toLowerCase() === "system portal v4.2"
      ) {
        node.remove();
      }
    });
  }

  function getOrdersSnapshot(limit = 1000) {
    return api(`/orders?limit=${limit}`);
  }

  function getTaskRunsSnapshot() {
    return api("/task-runs");
  }

  function getImportBatchSnapshot() {
    return api("/import-batches");
  }

  function getImportExceptionSnapshot() {
    return api("/import-exceptions");
  }

  function createStatusPill(status) {
    const normalized = String(status || "unknown").toLowerCase();
    let label = getStatusLabel(status);
    let className = "stitch-ui-tag stitch-ui-tag-neutral";

    if (normalized.includes("cancelling")) {
      label = translate("common.statusCancelling");
      className = "stitch-ui-tag stitch-ui-tag-warning";
    } else if (normalized.includes("cancel")) {
      label = translate("common.statusCancelled");
      className = "stitch-ui-tag stitch-ui-tag-error";
    } else if (normalized.includes("open")) {
      label = translate("common.statusPending");
      className = "stitch-ui-tag stitch-ui-tag-warning";
    } else if (normalized.includes("pending")) {
      label = translate("common.statusPending");
      className = "stitch-ui-tag stitch-ui-tag-neutral";
    } else if (normalized.includes("confirm")) {
      label = translate("common.statusConfirmed");
      className = "stitch-ui-tag stitch-ui-tag-success";
    } else if (normalized.includes("reschedule")) {
      label = translate("common.statusRescheduled");
      className = "stitch-ui-tag stitch-ui-tag-processing";
    }

    return `<span class="${className}">${label}</span>`;
  }

  function getStatusLabel(status) {
    const normalized = String(status || "unknown").toLowerCase();
    if (normalized.includes("cancelling")) return translate("common.statusCancelling");
    if (normalized.includes("cancel")) return translate("common.statusCancelled");
    if (normalized.includes("open")) return translate("common.statusPending");
    if (normalized.includes("pending")) return translate("common.statusPending");
    if (normalized.includes("confirm")) return translate("common.statusConfirmed");
    if (normalized.includes("reschedule")) return translate("common.statusRescheduled");
    return status || translate("common.statusUnknown");
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function showSystemToast({ tone = "success", title, body, metrics = [], icon, container = null, autoClose = true }) {
    let viewport = container ? qs("[data-system-toast-viewport='local']", container) : qs("[data-system-toast-viewport='global']");
    if (!viewport) {
      viewport = document.createElement("div");
      viewport.dataset.systemToastViewport = container ? "local" : "global";
      viewport.setAttribute("aria-live", "polite");
      viewport.setAttribute("aria-atomic", "true");
      if (container) {
        const anchor = qs("h3", container);
        if (anchor) {
          anchor.insertAdjacentElement("afterend", viewport);
        } else {
          container.prepend(viewport);
        }
      } else {
        document.body.appendChild(viewport);
      }
    }

    const toast = document.createElement("section");
    toast.className = `stitch-ui-system-toast is-${tone}`;
    toast.setAttribute("role", tone === "danger" ? "alert" : "status");
    const toastIcon = icon || (tone === "danger" ? "error" : tone === "warning" ? "info" : "check_circle");
    const metricMarkup = metrics.length
      ? `<div class="stitch-ui-system-toast-metrics">${metrics.map((metric) => `
          <div>
            <span>${escapeHtml(metric.label)}</span>
            <strong>${escapeHtml(metric.value)}</strong>
          </div>
        `).join("")}</div>`
      : "";
    toast.innerHTML = `
      <div class="stitch-ui-system-toast-icon">
        <span class="material-symbols-outlined">${toastIcon}</span>
      </div>
      <div class="stitch-ui-system-toast-copy">
        <h4>${escapeHtml(title)}</h4>
        ${body ? `<p>${escapeHtml(body)}</p>` : ""}
        ${metricMarkup}
      </div>
      <button type="button" class="stitch-ui-system-toast-close" aria-label="Close">
        <span class="material-symbols-outlined">close</span>
      </button>
    `;
    viewport.replaceChildren(toast);
    requestAnimationFrame(() => toast.classList.add("is-visible"));
    const closeToast = () => {
      toast.classList.remove("is-visible");
      window.setTimeout(() => {
        if (toast.parentElement === viewport) {
          toast.remove();
        }
      }, 220);
    };
    qs(".stitch-ui-system-toast-close", toast)?.addEventListener("click", closeToast);
    if (autoClose) {
      window.setTimeout(closeToast, tone === "success" ? 5200 : 7600);
    }
  }

  function splitRequestErrorMessage(error, fallback) {
    const message = formatRequestError(error, fallback);
    const lines = message.split("\n").map((line) => line.trim()).filter(Boolean);
    return {
      title: lines[0] || fallback,
      body: lines.slice(1).join("\n"),
    };
  }

  function getLocalizedUserManagementMessage(key, fallbackMessage) {
    const messages = {
      usernameExists: {
        en: "Login username already exists. Use a different username.",
        "zh-Hant": "登入帳號已存在，請更換帳號後重試。",
        "zh-Hans": "登录账号已存在，请更换账号后重试。",
      },
      passwordTooShort: {
        en: "Password must be at least 8 characters.",
        "zh-Hant": "密碼至少需要 8 位。",
        "zh-Hans": "密码至少需要 8 位。",
      },
      userNotFound: {
        en: "User record was not found. Refresh the page and try again.",
        "zh-Hant": "未找到該使用者，請重新整理頁面後再試。",
        "zh-Hans": "未找到该用户，请刷新页面后重试。",
      },
      platformAccountsMissing: {
        en: "Selected platform accounts no longer exist. Refresh the page and choose again.",
        "zh-Hant": "選取的平台帳號已不存在，請重新整理頁面後重新選擇。",
        "zh-Hans": "选中的平台账号已不存在，请刷新页面后重新选择。",
      },
      validationFailed: {
        en: "Check the login username, display name, role, password, and authorization fields.",
        "zh-Hant": "請檢查登入帳號、顯示名稱、角色、密碼與授權欄位。",
        "zh-Hans": "请检查登录账号、显示名称、角色、密码和授权字段。",
      },
    };
    return messages[key]?.[currentLanguage] || messages[key]?.["zh-Hans"] || fallbackMessage;
  }

  function normalizeUserManagementErrorMessage(error, fallbackMessage) {
    const rawMessage = error instanceof Error && error.message ? String(error.message) : "";
    const normalized = rawMessage.toLowerCase();
    const payloadDetail = error && typeof error === "object" && "payload" in error ? error.payload?.detail : null;
    if (Array.isArray(payloadDetail)) {
      return getLocalizedUserManagementMessage("validationFailed", fallbackMessage);
    }
    if (normalized.includes("username already exists")) {
      return getLocalizedUserManagementMessage("usernameExists", fallbackMessage);
    }
    if (normalized.includes("platform accounts not found")) {
      return getLocalizedUserManagementMessage("platformAccountsMissing", fallbackMessage);
    }
    if (normalized.includes("password") && normalized.includes("8")) {
      return getLocalizedUserManagementMessage("passwordTooShort", fallbackMessage);
    }
    if (normalized.includes("user") && normalized.includes("not found")) {
      return getLocalizedUserManagementMessage("userNotFound", fallbackMessage);
    }
    return fallbackMessage;
  }

  function showUserManagementErrorToast(error, title, container = null) {
    const requestId = error && typeof error === "object" && "requestId" in error
      ? error.requestId
      : "";
    showSystemToast({
      tone: "danger",
      title,
      body: normalizeUserManagementErrorMessage(error, title),
      metrics: requestId ? [{ label: translate("common.requestId"), value: requestId }] : [],
      icon: "error",
      container,
      autoClose: false,
    });
  }

  function formatBookedAt(value) {
    if (!value) return translate("dashboardPage.tbd");
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return value;
    return new Intl.DateTimeFormat(getCurrentLocale(), {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  }

  function createDetailGrid(items) {
    return items
      .map(
        ({ label, value }) => `
          <div class="bg-surface-container-low rounded-lg px-4 py-3">
            <p class="text-[11px] uppercase tracking-wider text-on-surface-variant font-semibold">${escapeHtml(label)}</p>
            <p class="mt-1 text-sm text-on-surface break-words">${escapeHtml(value || "-")}</p>
          </div>
        `,
      )
      .join("");
  }

  function ensureDashboardModal() {
    let modal = document.getElementById("stitch-order-modal");
    if (modal) {
      return modal;
    }

    modal = document.createElement("div");
    modal.id = "stitch-order-modal";
    modal.className = "fixed inset-0 z-[100] hidden items-center justify-center bg-slate-950/50 px-4 py-8";
    modal.innerHTML = `
      <div class="absolute inset-0" data-order-modal-close="overlay"></div>
      <div class="relative z-10 max-h-full w-full max-w-4xl overflow-hidden rounded-2xl bg-surface-container-lowest shadow-2xl">
        <div class="flex items-center justify-between border-b border-outline-variant/20 px-6 py-4">
          <div>
            <p class="text-xs font-semibold uppercase tracking-[0.18em] text-primary">${translate("dashboardPage.orderDetails")}</p>
            <h3 class="mt-1 text-2xl font-headline font-bold text-on-surface" data-order-modal-title>${translate("dashboardPage.orderDetails")}</h3>
          </div>
          <button type="button" class="rounded-full p-2 text-slate-500 transition-colors hover:bg-surface-container-low hover:text-on-surface" data-order-modal-close="button" aria-label="${translate("dashboardPage.detailClose")}">
            <span class="material-symbols-outlined">close</span>
          </button>
        </div>
        <div class="max-h-[75vh] overflow-y-auto px-6 py-6" data-order-modal-body></div>
      </div>
    `;
    document.body.appendChild(modal);

    modal.addEventListener("click", (event) => {
      const closeTarget = event.target.closest("[data-order-modal-close]");
      if (closeTarget) {
        modal.classList.add("hidden");
        modal.classList.remove("flex");
      }
    });

    if (!document.body.dataset.dashboardModalBound) {
      document.body.dataset.dashboardModalBound = "true";
      document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
          const activeModal = document.getElementById("stitch-order-modal");
          if (activeModal && !activeModal.classList.contains("hidden")) {
            activeModal.classList.add("hidden");
            activeModal.classList.remove("flex");
          }
        }
      });
    }

    return modal;
  }

  function getOrderTimelineText(key) {
    const isHant = currentLanguage === "zh-Hant";
    const isHans = currentLanguage === "zh-Hans";
    const dictionary = {
      title: isHant ? "訂單時間線" : isHans ? "订单时间线" : "Order Timeline",
      loading: isHant ? "正在載入時間線..." : isHans ? "正在加载时间线..." : "Loading timeline...",
      empty: isHant ? "暫無時間線記錄" : isHans ? "暂无时间线记录" : "No timeline records",
      failed: isHant ? "時間線載入失敗" : isHans ? "时间线加载失败" : "Timeline failed to load",
    };
    return dictionary[key] || key;
  }

  function renderOrderTimelineItems(items) {
    if (!items || items.length === 0) {
      return `<p class="rounded-lg bg-surface-container-low px-4 py-3 text-sm text-on-surface-variant">${getOrderTimelineText("empty")}</p>`;
    }
    return items
      .map((item) => `
        <article class="border-l-2 border-primary/30 pl-4">
          <div class="flex flex-wrap items-center gap-2">
            <span class="text-sm font-bold text-primary">${escapeHtml(item.title || item.event_type || "-")}</span>
            <span class="rounded-full bg-surface-container-low px-2 py-0.5 text-[11px] font-semibold text-on-surface-variant">${escapeHtml(item.source || "-")}</span>
            <span class="text-xs text-slate-400">${escapeHtml(formatDateTime(item.occurred_at))}</span>
          </div>
          ${item.summary ? `<p class="mt-2 whitespace-pre-wrap text-sm leading-6 text-on-surface-variant">${escapeHtml(item.summary)}</p>` : ""}
        </article>
      `)
      .join("");
  }

  async function hydrateOrderTimeline(order, root) {
    const container = qs("[data-order-timeline-list]", root);
    if (!container || !order?.id) {
      return;
    }
    try {
      const timeline = await api(`/orders/${order.id}/timeline`);
      container.innerHTML = renderOrderTimelineItems(timeline.items || []);
    } catch (error) {
      container.innerHTML = `<p class="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">${escapeHtml(formatRequestError(error, getOrderTimelineText("failed")))}</p>`;
    }
  }

  async function openOrderDetailModal(order) {
    const modal = ensureDashboardModal();
    const title = qs("[data-order-modal-title]", modal);
    const body = qs("[data-order-modal-body]", modal);
    if (title) {
      title.textContent = order.platform_order_id || translate("dashboardPage.orderDetails");
    }

    const basicItems = [
      { label: translate("dashboardPage.detailOrderId"), value: order.platform_order_id },
      { label: translate("dashboardPage.detailSupplierOrderId"), value: order.supplier_order_id },
      { label: translate("dashboardPage.detailPlatform"), value: order.source_platform },
      { label: translate("dashboardPage.detailStatus"), value: order.status },
      { label: translate("dashboardPage.bookedAt"), value: formatBookedAt(order.booked_at) },
      { label: translate("dashboardPage.travelDate"), value: formatTravelDate(order.travel_date) },
      { label: translate("dashboardPage.detailPax"), value: order.pax },
      { label: translate("dashboardPage.detailAmount"), value: formatCurrency(order.amount, order.currency) },
    ];
    const customerItems = [
      { label: translate("dashboardPage.detailCustomerName"), value: order.customer_name },
      { label: translate("dashboardPage.detailPhone"), value: order.phone },
      { label: translate("dashboardPage.detailEmail"), value: order.email },
    ];
    const productItems = [
      { label: translate("dashboardPage.detailProductName"), value: order.product_name },
      { label: translate("dashboardPage.detailProductCode"), value: order.product_code },
      { label: translate("dashboardPage.detailRemarks"), value: order.remarks },
    ];

    if (body) {
      body.innerHTML = `
        <section>
          <h4 class="text-sm font-bold uppercase tracking-[0.18em] text-on-surface-variant">${translate("dashboardPage.detailBasic")}</h4>
          <div class="mt-4 grid gap-3 md:grid-cols-2">${createDetailGrid(basicItems)}</div>
        </section>
        <section class="mt-8">
          <h4 class="text-sm font-bold uppercase tracking-[0.18em] text-on-surface-variant">${translate("dashboardPage.detailCustomer")}</h4>
          <div class="mt-4 grid gap-3 md:grid-cols-2">${createDetailGrid(customerItems)}</div>
        </section>
        <section class="mt-8">
          <h4 class="text-sm font-bold uppercase tracking-[0.18em] text-on-surface-variant">${translate("dashboardPage.detailProduct")}</h4>
          <div class="mt-4 grid gap-3 md:grid-cols-2">${createDetailGrid(productItems)}</div>
        </section>
        <section class="mt-8">
          <h4 class="text-sm font-bold uppercase tracking-[0.18em] text-on-surface-variant">${getOrderTimelineText("title")}</h4>
          <div class="mt-4 space-y-4" data-order-timeline-list>
            <p class="rounded-lg bg-surface-container-low px-4 py-3 text-sm text-on-surface-variant">${getOrderTimelineText("loading")}</p>
          </div>
        </section>
        <section class="mt-8">
          <h4 class="text-sm font-bold uppercase tracking-[0.18em] text-on-surface-variant">${translate("dashboardPage.detailRaw")}</h4>
          <pre class="mt-4 overflow-x-auto rounded-xl bg-slate-950 px-4 py-4 text-xs leading-6 text-slate-100">${escapeHtml(JSON.stringify(order.raw_payload || {}, null, 2))}</pre>
        </section>
      `;
      hydrateOrderTimeline(order, body).catch((error) => console.error(error));
    }

    modal.classList.remove("hidden");
    modal.classList.add("flex");
  }

  function getImportUiText(key) {
    const isHant = currentLanguage === "zh-Hant";
    const isHans = currentLanguage === "zh-Hans";
    const dictionary = {
      importAction: isHant ? "匯入" : isHans ? "导入" : "Import",
      cannotImport: isHant ? "無法匯入" : isHans ? "无法导入" : "Cannot Import",
      importable: isHant ? "可匯入" : isHans ? "可导入" : "Importable",
      preprocessed: isHant ? "已預處理" : isHans ? "已预处理" : "Preprocessed",
      analysisPending: isHant ? "分析中" : isHans ? "分析中" : "Analyzing",
      detailTitle: isHant ? "無法匯入原因" : isHans ? "无法导入原因" : "Cannot Import Reason",
      detailClose: isHant ? "關閉" : isHans ? "关闭" : "Close",
      noReason: isHant ? "暫無詳細原因" : isHans ? "暂无详细原因" : "No detailed reason available",
    };
    return dictionary[key] || key;
  }

  function ensureImportAnalysisModal() {
    let modal = document.getElementById("stitch-import-analysis-modal");
    if (modal) {
      return modal;
    }

    modal = document.createElement("div");
    modal.id = "stitch-import-analysis-modal";
    modal.className = "fixed inset-0 z-[110] hidden items-center justify-center bg-slate-950/55 px-4 py-8";
    modal.innerHTML = `
      <div class="absolute inset-0" data-import-analysis-close="overlay"></div>
      <div class="relative z-10 w-full max-w-2xl overflow-hidden rounded-2xl bg-surface-container-lowest shadow-2xl">
        <div class="flex items-center justify-between border-b border-outline-variant/20 px-6 py-4">
          <div>
            <p class="text-xs font-semibold uppercase tracking-[0.18em] text-error">${getImportUiText("cannotImport")}</p>
            <h3 class="mt-1 text-2xl font-headline font-bold text-on-surface" data-import-analysis-title>${getImportUiText("detailTitle")}</h3>
          </div>
          <button type="button" class="rounded-full p-2 text-slate-500 transition-colors hover:bg-surface-container-low hover:text-on-surface" data-import-analysis-close="button" aria-label="${getImportUiText("detailClose")}">
            <span class="material-symbols-outlined">close</span>
          </button>
        </div>
        <div class="max-h-[70vh] overflow-y-auto px-6 py-6" data-import-analysis-body></div>
      </div>
    `;
    document.body.appendChild(modal);

    modal.addEventListener("click", (event) => {
      const closeTarget = event.target.closest("[data-import-analysis-close]");
      if (closeTarget) {
        modal.classList.add("hidden");
        modal.classList.remove("flex");
      }
    });

    if (!document.body.dataset.importAnalysisModalBound) {
      document.body.dataset.importAnalysisModalBound = "true";
      document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
          const activeModal = document.getElementById("stitch-import-analysis-modal");
          if (activeModal && !activeModal.classList.contains("hidden")) {
            activeModal.classList.add("hidden");
            activeModal.classList.remove("flex");
          }
        }
      });
    }

    return modal;
  }

  function openImportAnalysisModal(fileItem) {
    const modal = ensureImportAnalysisModal();
    const title = qs("[data-import-analysis-title]", modal);
    const body = qs("[data-import-analysis-body]", modal);
    if (title) {
      title.textContent = fileItem?.file_name || getImportUiText("detailTitle");
    }
    if (body) {
      body.innerHTML = `
        <div class="space-y-4">
          <div class="rounded-xl bg-error-container/40 px-4 py-3">
            <p class="text-sm font-semibold text-error">${escapeHtml(fileItem?.analysis_summary || getImportUiText("cannotImport"))}</p>
          </div>
          <div class="rounded-xl bg-surface-container-low px-4 py-4">
            <pre class="whitespace-pre-wrap break-words text-sm leading-7 text-on-surface">${escapeHtml(fileItem?.analysis_detail || getImportUiText("noReason"))}</pre>
          </div>
        </div>
      `;
    }

    modal.classList.remove("hidden");
    modal.classList.add("flex");
  }

  function applyDashboardStaticTranslations() {
    setPlaceholder('header input[type="text"]', translate("dashboardPage.searchPlaceholder"));
    setText("main h2", translate("dashboardPage.title"));
    setText("main h2 + p", translate("dashboardPage.subtitle"));

    const metricCards = qsa(".grid.grid-cols-12.gap-6 .col-span-12.lg\\:col-span-4 > div");
    if (metricCards[0]) setText("p.text-xs", translate("dashboardPage.processedToday"), metricCards[0]);
    if (metricCards[1]) setText("p.text-xs", translate("dashboardPage.syncStatus"), metricCards[1]);

    const filterButtons = qsa(".bg-surface-container-lowest.p-4.rounded-xl.mb-8 .bg-surface-container-high");
    if (filterButtons[0]) {
      setText("span.text-sm.font-medium", translate("dashboardPage.dateRange"), filterButtons[0]);
    }
    if (filterButtons[1]) {
      const label = qs("span.text-sm.font-medium", filterButtons[1]);
      if (label && !qs("#stitch-dashboard-platform-filter", filterButtons[1])) {
        label.textContent = `${translate("dashboardPage.platformFilterLabel")}: ${translate("dashboardPage.allPlatforms")}`;
      }
    }

    const actionButtons = qsa(".bg-surface-container-lowest.p-4.rounded-xl.mb-8 button");
    if (actionButtons[0]) actionButtons[0].lastChild.textContent = ` ${translate("dashboardPage.exportCsv")}`;
    if (actionButtons[1]) actionButtons[1].textContent = translate("dashboardPage.createManual");
    if (actionButtons[1]) {
      actionButtons[1].classList.toggle("hidden", !hasPermission("imports.manage"));
    }

    const headers = qsa("table thead th");
    const labels = [
      translate("dashboardPage.tableTime"),
      translate("dashboardPage.tableDate"),
      translate("dashboardPage.tableSource"),
      translate("dashboardPage.tablePlacer"),
      translate("dashboardPage.tableEmail"),
      translate("dashboardPage.tablePax"),
      translate("dashboardPage.tableStatus"),
    ];
    headers.forEach((header, index) => {
      if (labels[index]) header.textContent = labels[index];
    });
  }

  async function hydrateDashboard() {
    applyDashboardStaticTranslations();

    const [dashboard, accounts] = await Promise.all([api("/dashboard"), api("/platform-accounts")]);
    const metricCards = qsa(".grid.grid-cols-12.gap-6 .col-span-12.lg\\:col-span-4 > div");
    const actionButtons = qsa(".bg-surface-container-lowest.p-4.rounded-xl.mb-8 button");
    const exportButton = actionButtons[0];
    if (exportButton) {
      exportButton.classList.toggle("hidden", !hasPermission("orders.export"));
    }

    if (metricCards[0]) {
      const valueNode = qs("p.text-3xl", metricCards[0]);
      if (valueNode) valueNode.textContent = String(dashboard.order_count || 0);
    }

    if (metricCards[1]) {
      const statusNode = qs("p.text-xl", metricCards[1]);
      if (statusNode) {
        statusNode.textContent = dashboard.latest_run_message
          ? translate("common.live")
          : translate("common.awaitingSync");
      }
    }

    const searchInput = qs('header input[type="text"]');
    const filterBar = qs(".bg-surface-container-lowest.p-4.rounded-xl.mb-8");
    const leftFilterGroup = filterBar ? qs(".flex.items-center.gap-3", filterBar) : null;
    if (leftFilterGroup) {
      leftFilterGroup.classList.add("flex-wrap");
    }
    const existingBookedStartDate = document.getElementById("stitch-dashboard-booked-start-date");
    const existingBookedEndDate = document.getElementById("stitch-dashboard-booked-end-date");
    const existingTravelStartDate = document.getElementById("stitch-dashboard-travel-start-date");
    const existingTravelEndDate = document.getElementById("stitch-dashboard-travel-end-date");
    const existingPlatformSelect = document.getElementById("stitch-dashboard-platform-filter");
    const existingAccountSelect = document.getElementById("stitch-dashboard-account-filter");
    const existingStatusSelect = document.getElementById("stitch-dashboard-status-filter");
    const previousFilterValues = {
      bookedStartDate: existingBookedStartDate?.value || "",
      bookedEndDate: existingBookedEndDate?.value || "",
      travelStartDate: existingTravelStartDate?.value || "",
      travelEndDate: existingTravelEndDate?.value || "",
      platform: existingPlatformSelect?.value || "",
      account: existingAccountSelect?.value || "",
      status: existingStatusSelect?.value || "",
    };

    function ensureFilterShell(id, iconName) {
      let shell = document.getElementById(id);
      if (shell) {
        addClasses(shell, "stitch-ui-filter-shell");
        return shell;
      }
      if (!leftFilterGroup) {
        return null;
      }
      shell = document.createElement("div");
      shell.id = id;
      shell.className = "bg-surface-container-high rounded-lg px-4 py-2 flex items-center gap-3 stitch-ui-filter-shell";
      shell.innerHTML = `<span class="material-symbols-outlined text-slate-500 text-lg">${iconName}</span>`;
      leftFilterGroup.appendChild(shell);
      return shell;
    }

    function renderSelectFilter(shell, labelText, selectId, options, selectedValue) {
      if (!shell) {
        return null;
      }
      addClasses(shell, "stitch-ui-filter-shell");
      shell.classList.remove("cursor-pointer");
      shell.innerHTML = `
        <span class="material-symbols-outlined text-slate-500 text-lg">${qs(".material-symbols-outlined", shell)?.textContent || "filter_list"}</span>
        <label class="text-sm font-medium text-slate-700">${labelText}</label>
        <select id="${selectId}" class="stitch-ui-field stitch-ui-field-inline bg-transparent border-none py-0 pr-6 text-sm font-medium text-on-surface focus:ring-0">
          ${options
            .map(
              (option) =>
                `<option value="${escapeHtml(String(option.value))}">${escapeHtml(option.label)}</option>`,
            )
            .join("")}
        </select>
      `;
      const select = qs(`#${selectId}`, shell);
      if (select) {
        select.value = selectedValue;
      }
      return select;
    }

    const filterButtons = qsa(".bg-surface-container-lowest.p-4.rounded-xl.mb-8 .bg-surface-container-high");
    const bookedDateFilterButton = filterButtons[0];
    const platformFilterButton = filterButtons[1];
    const travelDateFilterButton = ensureFilterShell("stitch-dashboard-travel-date-filter-shell", "flight_takeoff");
    if (leftFilterGroup && platformFilterButton && travelDateFilterButton) {
      leftFilterGroup.insertBefore(travelDateFilterButton, platformFilterButton);
    }
    const accountFilterButton = ensureFilterShell("stitch-dashboard-account-filter-shell", "badge");
    const statusFilterButton = ensureFilterShell("stitch-dashboard-status-filter-shell", "tune");

    const platformOptions = [
      { value: "", label: translate("dashboardPage.allPlatforms") },
      ...Array.from(new Set(accounts.map((account) => account.source_platform).filter(Boolean)))
        .sort()
        .map((platform) => ({ value: platform, label: platform })),
    ];
    const accountOptions = [
      { value: "", label: translate("dashboardPage.allAccounts") },
      ...accounts.map((account) => ({
        value: String(account.id),
        label: `${account.source_platform} / ${account.name}`,
      })),
    ];
    const statusOptions = [
      { value: "", label: translate("dashboardPage.allStatuses") },
      { value: "pending", label: translate("common.statusPending") },
      { value: "confirmed", label: translate("common.statusConfirmed") },
      { value: "cancelled", label: translate("common.statusCancelled") },
      { value: "cancelling", label: translate("common.statusCancelling") },
      { value: "rescheduled", label: translate("common.statusRescheduled") },
    ];

    function renderDateRangeFilter(shell, labelText, startInputId, endInputId, startValue, endValue, iconName) {
      if (!shell) {
        return { startInput: null, endInput: null };
      }
      shell.classList.remove("cursor-pointer");
      addClasses(shell, "stitch-ui-filter-shell");
      shell.innerHTML = `
        <span class="material-symbols-outlined text-slate-500 text-lg">calendar_today</span>
        <label class="text-sm font-medium text-slate-700">${labelText}</label>
        <input id="${startInputId}" type="date" class="stitch-ui-field stitch-ui-field-inline bg-transparent border-none py-0 px-1 text-sm font-medium text-on-surface focus:ring-0" value="${startValue}" />
        <span class="text-slate-400 text-sm">-</span>
        <input id="${endInputId}" type="date" class="stitch-ui-field stitch-ui-field-inline bg-transparent border-none py-0 px-1 text-sm font-medium text-on-surface focus:ring-0" value="${endValue}" />
      `;
      const icon = qs(".material-symbols-outlined", shell);
      if (icon) {
        icon.textContent = iconName;
      }
      return {
        startInput: qs(`#${startInputId}`, shell),
        endInput: qs(`#${endInputId}`, shell),
      };
    }

    const bookedDateInputs = renderDateRangeFilter(
      bookedDateFilterButton,
      translate("dashboardPage.bookedDateFilterLabel"),
      "stitch-dashboard-booked-start-date",
      "stitch-dashboard-booked-end-date",
      previousFilterValues.bookedStartDate,
      previousFilterValues.bookedEndDate,
      "calendar_today",
    );
    const travelDateInputs = renderDateRangeFilter(
      travelDateFilterButton,
      translate("dashboardPage.travelDateFilterLabel"),
      "stitch-dashboard-travel-start-date",
      "stitch-dashboard-travel-end-date",
      previousFilterValues.travelStartDate,
      previousFilterValues.travelEndDate,
      "flight_takeoff",
    );
    const bookedStartDateInput = bookedDateInputs.startInput;
    const bookedEndDateInput = bookedDateInputs.endInput;
    const travelStartDateInput = travelDateInputs.startInput;
    const travelEndDateInput = travelDateInputs.endInput;

    const platformSelect = renderSelectFilter(
      platformFilterButton,
      translate("dashboardPage.platformFilterLabel"),
      "stitch-dashboard-platform-filter",
      platformOptions,
      previousFilterValues.platform,
    );
    const accountSelect = renderSelectFilter(
      accountFilterButton,
      translate("dashboardPage.accountFilterLabel"),
      "stitch-dashboard-account-filter",
      accountOptions,
      previousFilterValues.account,
    );
    const statusSelect = renderSelectFilter(
      statusFilterButton,
      translate("dashboardPage.statusFilterLabel"),
      "stitch-dashboard-status-filter",
      statusOptions,
      previousFilterValues.status,
    );

    const tbody = qs("table tbody");
    const paginationContainer = qsa(".px-6.py-5.bg-surface-container-lowest")[0];
    let orders = [];
    let currentFilteredOrders = [];
    let currentVisibleOrders = [];
    let currentPage = 1;
    let dashboardRefreshTimer = null;
    let lastOrdersRequestId = 0;
    let pageSize = Number(sessionStorage.getItem("stitch-dashboard-page-size") || 10);
    if (![10, 20, 50].includes(pageSize)) {
      pageSize = 10;
    }

    function buildPageNumbers(pageCount) {
      if (pageCount <= 7) {
        return Array.from({ length: pageCount }, (_, index) => index + 1);
      }

      const pages = new Set([1, pageCount, currentPage - 1, currentPage, currentPage + 1]);
      const normalized = Array.from(pages).filter((page) => page >= 1 && page <= pageCount).sort((a, b) => a - b);
      const output = [];
      for (let index = 0; index < normalized.length; index += 1) {
        const page = normalized[index];
        const previous = normalized[index - 1];
        if (previous && page - previous > 1) {
          output.push("ellipsis");
        }
        output.push(page);
      }
      return output;
    }

    function renderPaginationControls(totalOrders) {
      if (!paginationContainer) {
        return;
      }
      addClasses(paginationContainer, "stitch-ui-pagination");

      const pageCount = Math.max(1, Math.ceil(totalOrders / pageSize));
      if (currentPage > pageCount) {
        currentPage = pageCount;
      }

      const pageOptions = [10, 20, 50]
        .map(
          (size) => `<option value="${size}" ${size === pageSize ? "selected" : ""}>${size}</option>`,
        )
        .join("");
      const pageButtons = buildPageNumbers(pageCount)
        .map((item) => {
          if (item === "ellipsis") {
            return '<span class="stitch-ui-pagination-ellipsis">...</span>';
          }
          const active = item === currentPage;
          return `
            <button type="button" data-dashboard-page="${item}" class="stitch-ui-pagination-item ${active ? "is-active" : ""}">
              ${item}
            </button>
          `;
        })
        .join("");

      paginationContainer.innerHTML = `
        <p class="stitch-ui-pagination-summary"></p>
        <div class="stitch-ui-pagination-meta">
          <label class="stitch-ui-page-size stitch-ui-dashboard-page-size">
            <span>${translate("dashboardPage.pageSize")}</span>
            <select id="stitch-dashboard-page-size" class="stitch-ui-page-size-select">
              ${pageOptions}
            </select>
          </label>
          <span class="stitch-ui-pagination-summary">${translate("dashboardPage.pageSummary", { current: currentPage, total: pageCount })}</span>
          <div class="stitch-ui-pagination-pages">
            <button type="button" data-dashboard-prev class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentPage <= 1 ? "is-disabled" : ""}" ${currentPage <= 1 ? "disabled" : ""}>
              <span class="material-symbols-outlined">chevron_left</span>
            </button>
            ${pageButtons}
            <button type="button" data-dashboard-next class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentPage >= pageCount ? "is-disabled" : ""}" ${currentPage >= pageCount ? "disabled" : ""}>
              <span class="material-symbols-outlined">chevron_right</span>
            </button>
          </div>
        </div>
      `;

      const pageSizeSelect = qs("#stitch-dashboard-page-size", paginationContainer);
      if (pageSizeSelect && !pageSizeSelect.dataset.bound) {
        pageSizeSelect.dataset.bound = "true";
        pageSizeSelect.addEventListener("change", (event) => {
          pageSize = Number(event.target.value) || 10;
          sessionStorage.setItem("stitch-dashboard-page-size", String(pageSize));
          currentPage = 1;
          renderDashboardRows(currentFilteredOrders);
        });
      }

      const prevButton = qs("[data-dashboard-prev]", paginationContainer);
      if (prevButton && !prevButton.dataset.bound) {
        prevButton.dataset.bound = "true";
        prevButton.addEventListener("click", () => {
          if (currentPage > 1) {
            currentPage -= 1;
            renderDashboardRows(currentFilteredOrders);
          }
        });
      }

      const nextButton = qs("[data-dashboard-next]", paginationContainer);
      if (nextButton && !nextButton.dataset.bound) {
        nextButton.dataset.bound = "true";
        nextButton.addEventListener("click", () => {
          const pageCountForClick = Math.max(1, Math.ceil(currentFilteredOrders.length / pageSize));
          if (currentPage < pageCountForClick) {
            currentPage += 1;
            renderDashboardRows(currentFilteredOrders);
          }
        });
      }

      qsa("[data-dashboard-page]", paginationContainer).forEach((button) => {
        if (button.dataset.bound) {
          return;
        }
        button.dataset.bound = "true";
        button.addEventListener("click", () => {
          const nextPage = Number(button.getAttribute("data-dashboard-page"));
          if (!Number.isNaN(nextPage)) {
            currentPage = nextPage;
            renderDashboardRows(currentFilteredOrders);
          }
        });
      });
      applyEnterpriseComponentSkin(paginationContainer);
    }

    function renderDashboardRows(filteredOrders) {
      if (!tbody) return;
      const pageCount = Math.max(1, Math.ceil(filteredOrders.length / pageSize));
      if (currentPage > pageCount) {
        currentPage = pageCount;
      }
      const startIndex = filteredOrders.length === 0 ? 0 : (currentPage - 1) * pageSize;
      const endIndex = Math.min(startIndex + pageSize, filteredOrders.length);

      if (filteredOrders.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan="7" class="px-6 py-10 text-center text-sm text-on-surface-variant">
              ${translate("dashboardPage.noMatchingOrders")}
            </td>
          </tr>
        `;
        currentVisibleOrders = [];
      } else {
        currentVisibleOrders = filteredOrders.slice(startIndex, endIndex);
        tbody.innerHTML = currentVisibleOrders
          .map((order, index) => {
            const tone = index % 2 === 1 ? "bg-surface-container-low" : "";
            const initials = (order.customer_name || "NA")
              .split("")
              .filter((char) => /[A-Za-z\u4e00-\u9fa5]/.test(char))
              .slice(0, 2)
              .join("")
              .toUpperCase();
            return `
              <tr class="${tone} cursor-pointer hover:bg-surface-container-high transition-colors group" data-dashboard-order-index="${index}">
                <td class="px-6 py-5 font-headline font-bold text-primary">${escapeHtml(formatBookedAt(order.booked_at))}</td>
                <td class="px-6 py-5 text-sm text-slate-600 font-medium">${formatTravelDate(order.travel_date)}</td>
                <td class="px-6 py-5"><span class="text-sm font-semibold">${order.source_platform}</span></td>
                <td class="px-6 py-5">
                  <div class="flex items-center gap-3">
                    <div class="w-8 h-8 rounded-full bg-primary-fixed flex items-center justify-center text-on-primary-fixed-variant text-xs font-bold">${initials || "NA"}</div>
                    <span class="text-sm font-semibold text-on-surface">${order.customer_name || translate("dashboardPage.unnamedCustomer")}</span>
                  </div>
                </td>
                <td class="px-6 py-5 text-sm text-slate-500">${order.email || "-"}</td>
                <td class="px-6 py-5 text-sm text-slate-600 font-semibold">${order.pax ?? "-"}</td>
                <td class="px-6 py-5 text-right">${createStatusPill(order.status)}</td>
              </tr>
            `;
          })
          .join("");
      }

      renderPaginationControls(filteredOrders.length);

      const paginationHint = qs("p.text-xs.font-medium", paginationContainer);
      if (paginationHint) {
        const shown = filteredOrders.length === 0 ? "0-0" : `${startIndex + 1}-${endIndex}`;
        paginationHint.textContent = translate("dashboardPage.showingOrders", {
          range: shown,
          total: filteredOrders.length,
        });
      }
    }

    function buildDashboardOrderParams({ limit = "500" } = {}) {
      const params = new URLSearchParams();
      if (limit) {
        params.set("limit", limit);
      }
      const keyword = (searchInput?.value || "").trim();
      const selectedPlatform = platformSelect?.value || "";
      const selectedAccount = accountSelect?.value || "";
      const selectedStatus = statusSelect?.value || "";
      const selectedBookedStartDate = bookedStartDateInput?.value || "";
      const selectedBookedEndDate = bookedEndDateInput?.value || "";
      const selectedTravelStartDate = travelStartDateInput?.value || "";
      const selectedTravelEndDate = travelEndDateInput?.value || "";

      if (keyword) params.set("keyword", keyword);
      if (selectedPlatform) params.set("source_platform", selectedPlatform);
      if (selectedAccount) params.set("platform_account_id", selectedAccount);
      if (selectedStatus) params.set("status", selectedStatus);
      if (selectedBookedStartDate) params.set("booked_date_from", selectedBookedStartDate);
      if (selectedBookedEndDate) params.set("booked_date_to", selectedBookedEndDate);
      if (selectedTravelStartDate) params.set("travel_date_from", selectedTravelStartDate);
      if (selectedTravelEndDate) params.set("travel_date_to", selectedTravelEndDate);
      return params;
    }

    async function loadDashboardOrders({ resetPage = true } = {}) {
      const params = buildDashboardOrderParams();
      const requestId = ++lastOrdersRequestId;
      const nextOrders = await api(`/orders?${params.toString()}`);
      if (requestId !== lastOrdersRequestId) {
        return;
      }

      orders = nextOrders;
      currentFilteredOrders = nextOrders;
      if (resetPage) {
        currentPage = 1;
      }
      renderDashboardRows(nextOrders);
    }

    function scheduleDashboardRefresh({ resetPage = true, delay = 0 } = {}) {
      if (dashboardRefreshTimer) {
        window.clearTimeout(dashboardRefreshTimer);
      }
      dashboardRefreshTimer = window.setTimeout(() => {
        loadDashboardOrders({ resetPage }).catch((error) => {
          console.error(error);
        });
      }, delay);
    }

    if (searchInput && !searchInput.dataset.dashboardBound) {
      searchInput.dataset.dashboardBound = "true";
      searchInput.addEventListener("input", () => {
        scheduleDashboardRefresh({ resetPage: true, delay: 250 });
      });
    }

    if (platformSelect && !platformSelect.dataset.dashboardBound) {
      platformSelect.dataset.dashboardBound = "true";
      platformSelect.addEventListener("change", () => {
        scheduleDashboardRefresh({ resetPage: true });
      });
    }

    if (accountSelect && !accountSelect.dataset.dashboardBound) {
      accountSelect.dataset.dashboardBound = "true";
      accountSelect.addEventListener("change", () => {
        scheduleDashboardRefresh({ resetPage: true });
      });
    }

    if (statusSelect && !statusSelect.dataset.dashboardBound) {
      statusSelect.dataset.dashboardBound = "true";
      statusSelect.addEventListener("change", () => {
        scheduleDashboardRefresh({ resetPage: true });
      });
    }

    if (bookedStartDateInput && !bookedStartDateInput.dataset.dashboardBound) {
      bookedStartDateInput.dataset.dashboardBound = "true";
      bookedStartDateInput.addEventListener("change", () => {
        scheduleDashboardRefresh({ resetPage: true });
      });
    }

    if (bookedEndDateInput && !bookedEndDateInput.dataset.dashboardBound) {
      bookedEndDateInput.dataset.dashboardBound = "true";
      bookedEndDateInput.addEventListener("change", () => {
        scheduleDashboardRefresh({ resetPage: true });
      });
    }

    if (travelStartDateInput && !travelStartDateInput.dataset.dashboardBound) {
      travelStartDateInput.dataset.dashboardBound = "true";
      travelStartDateInput.addEventListener("change", () => {
        scheduleDashboardRefresh({ resetPage: true });
      });
    }

    if (travelEndDateInput && !travelEndDateInput.dataset.dashboardBound) {
      travelEndDateInput.dataset.dashboardBound = "true";
      travelEndDateInput.addEventListener("change", () => {
        scheduleDashboardRefresh({ resetPage: true });
      });
    }

    if (tbody && !tbody.dataset.dashboardBound) {
      tbody.dataset.dashboardBound = "true";
      tbody.addEventListener("click", (event) => {
        const row = event.target.closest("[data-dashboard-order-index]");
        if (!row) {
          return;
        }
        const index = Number(row.getAttribute("data-dashboard-order-index"));
        const order = currentVisibleOrders[index];
        if (order) {
          openOrderDetailModal(order);
        }
      });
    }

    if (exportButton && !exportButton.dataset.dashboardBound) {
      exportButton.dataset.dashboardBound = "true";
      exportButton.addEventListener("click", async () => {
        const params = buildDashboardOrderParams({ limit: null });
        const token = getAuthToken();
        const response = await fetch(`${API_BASE}/orders/export?${params.toString()}`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (!response.ok) {
          const data = await response.json().catch(() => ({}));
          alert(formatRequestError(createRequestError(data.detail, response.status, data.request_id), translate("common.requestFailed")));
          return;
        }
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement("a");
        const dateStamp = new Date().toISOString().slice(0, 10);
        anchor.href = url;
        anchor.download = `${translate("dashboardPage.exportFileName")}-${dateStamp}.csv`;
        document.body.appendChild(anchor);
        anchor.click();
        anchor.remove();
        URL.revokeObjectURL(url);
      });
    }

    await loadDashboardOrders();
  }

  function createAccountOptions(accounts) {
    return accounts
      .map((item) => `<option value="${item.id}">${item.source_platform} / ${item.name}</option>`)
      .join("");
  }

  function getAccountLabel(account) {
    return `${account.source_platform} / ${account.name}`;
  }

  function getImportMethodLabel(method) {
    const labels = {
      manual_upload: { en: "Manual Upload", "zh-Hans": "手动上传", "zh-Hant": "手動上傳" },
      manual_scan: { en: "Manual Sync Scan", "zh-Hans": "手动同步扫描", "zh-Hant": "手動同步掃描" },
      scheduled_scan: { en: "Scheduled Sync Scan", "zh-Hans": "定时同步扫描", "zh-Hant": "定時同步掃描" },
      directory_scan: { en: "Directory Scan", "zh-Hans": "目录扫描", "zh-Hant": "目錄掃描" },
    };
    if (!method) {
      return currentLanguage === "en" ? "Not recorded" : currentLanguage === "zh-Hant" ? "未記錄" : "未记录";
    }
    return labels[method]?.[currentLanguage] || labels[method]?.en || (currentLanguage === "en" ? "Unknown" : "未知");
  }

  function getImportMethodTitle() {
    if (currentLanguage === "en") return "Import Method";
    return currentLanguage === "zh-Hant" ? "上傳方式" : "上传方式";
  }

  function renderImportFileList(files, accountId) {
    if (!files.length) {
      return `
        <div class="p-4 bg-surface-container-low rounded-lg text-sm text-on-surface-variant">
          ${translate("importsPage.noVisibleImportFiles")}
        </div>
      `;
    }

    return files
      .map((item) => {
        const stateLabel = item.processed
          ? `${translate("common.processed")} / ${item.batch_status || translate("common.completed")}`
          : item.analysis_status === "unimportable"
            ? getImportUiText("cannotImport")
            : item.analysis_status === "importable"
              ? `${getImportUiText("importable")}${item.transformed ? ` · ${getImportUiText("preprocessed")}` : ""}`
              : getImportUiText("analysisPending");
        const summary = item.analysis_summary
          ? `<p class="mt-1 text-[11px] leading-5 text-on-surface-variant break-words">${escapeHtml(item.analysis_summary)}</p>`
          : "";
        const targetAccountId = item.platform_account_id || accountId;
        const methodLabel = getImportMethodLabel(item.import_method);
        const filePathAttribute = item.file_path ? ` data-run-sync-file-path="${escapeHtml(item.file_path)}"` : "";
        const action = item.processed
          ? `<span class="ml-4 shrink-0 stitch-ui-import-action stitch-ui-import-action-success">${translate("common.processed")}</span>`
          : item.analysis_status === "unimportable"
            ? `<button data-show-import-analysis="${escapeHtml(item.file_name)}" class="ml-4 shrink-0 stitch-ui-import-action stitch-ui-import-action-danger">${getImportUiText("cannotImport")}</button>`
            : `<button data-run-sync-file="${escapeHtml(item.file_name)}"${filePathAttribute} data-platform-account-id="${targetAccountId}" class="ml-4 shrink-0 stitch-ui-import-action stitch-ui-import-action-primary">${getImportUiText("importAction")}</button>`;
        return `
          <div class="flex items-center justify-between p-4 bg-surface-container-low rounded-lg">
            <div class="flex items-center gap-3 min-w-0">
              <span class="material-symbols-outlined text-primary shrink-0">description</span>
              <div class="min-w-0">
                <p class="text-sm font-semibold truncate">${item.file_name}</p>
                <p class="mt-1 text-[11px] text-on-surface-variant">${translate("importsPage.uploadTime")}: ${formatDateTime(item.uploaded_at)}</p>
                <p class="text-[11px] text-on-surface-variant">${getImportMethodTitle()}: ${escapeHtml(methodLabel)}</p>
                ${summary}
                <p class="text-[10px] uppercase text-on-surface-variant">${formatBytes(item.size_bytes)} · ${stateLabel}</p>
              </div>
            </div>
            ${action}
          </div>
        `;
      })
      .join("");
  }

  function renderExceptionRows(exceptions, batchFileNameMap) {
    return exceptions
      .map((item) => {
        const isOpen = String(item.status || "open").toLowerCase() === "open";
        const actionStatus = isOpen ? "resolved" : "open";
        const actionLabel = isOpen ? translate("importsPage.resolveException") : translate("importsPage.reopenException");
        return `
          <tr class="bg-surface group hover:bg-surface-container-low transition-colors rounded-lg overflow-hidden">
            <td class="py-4 px-4 font-bold text-primary rounded-l-lg">${escapeHtml(batchFileNameMap.get(item.batch_id) || item.raw_payload?.source_file_name || `#EX-${item.id}`)}</td>
            <td class="py-4 px-4 font-semibold text-on-surface">${escapeHtml(item.message || translate("common.noData"))}</td>
            <td class="py-4 px-4 text-on-surface-variant italic">${escapeHtml(item.exception_type || "-")}</td>
            <td class="py-4 px-4 font-bold text-primary">${item.row_number ?? "-"}</td>
            <td class="py-4 px-4 rounded-r-lg">
              <div class="flex flex-col items-start gap-2">
                ${createStatusPill(item.status || "open")}
                <button type="button" class="text-xs font-bold text-primary hover:underline" data-import-exception-id="${item.id}" data-import-exception-status="${actionStatus}">
                  ${escapeHtml(actionLabel)}
                </button>
              </div>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  function applyImportsStaticTranslations() {
    setPlaceholder('header input[type="text"]', translate("importsPage.searchPlaceholder"));
    setText("main h2", translate("importsPage.title"));
    setText("main h2 + p", translate("importsPage.subtitle"));

    const auditButton = qsa(".mb-10.flex.justify-between.items-end button")[0];
    if (auditButton) auditButton.lastChild.textContent = ` ${translate("importsPage.viewAuditLog")}`;

    const uploadCard = qsa(".col-span-12.lg\\:col-span-5 .bg-surface-container-lowest")[0];
    if (uploadCard) {
      setText("h3", translate("importsPage.uploadTitle"), uploadCard);
      const dropzone = qs(".border-2.border-dashed", uploadCard);
      if (dropzone) {
        setText("p.font-bold", translate("importsPage.uploadHintTitle"), dropzone);
        setText("p.text-xs", translate("importsPage.uploadHintSubtitle"), dropzone);
      }
    }

    const progressCard = qs("[data-import-summary-card]");
    if (progressCard) {
      setText("h3", translate("importsPage.recognitionTitle"), progressCard);
      const summaryLabels = [
        ["[data-import-summary-time-label]", "importsPage.lastSync"],
        ["[data-import-summary-files-label]", "importsPage.filesScanned"],
        ["[data-import-summary-created-label]", "importsPage.createdOrders"],
        ["[data-import-summary-updated-label]", "importsPage.updatedOrders"],
        ["[data-import-summary-exceptions-label]", "importsPage.exceptionCount"],
        ["[data-import-summary-scope]", "importsPage.summaryScope"],
      ];
      summaryLabels.forEach(([selector, key]) => {
        setText(selector, translate(key), progressCard);
      });
    }

    const pendingSection = qsa(".col-span-12.lg\\:col-span-7.bg-surface-container-lowest")[0];
    if (pendingSection) {
      const titles = qsa("h3, p.text-sm", pendingSection);
      if (titles[0]) titles[0].textContent = translate("importsPage.pendingOrdersTitle");
      if (titles[1]) titles[1].textContent = translate("importsPage.pendingOrdersSubtitle");
      const exportButton = qs("button", pendingSection);
      if (exportButton) exportButton.lastChild.textContent = ` ${translate("importsPage.exportExcel")}`;

      const headers = qsa("thead th", pendingSection);
      const headerLabels = [
        translate("importsPage.tableFileName"),
        translate("importsPage.tableClient"),
        translate("importsPage.tableDestination"),
        translate("importsPage.tableValue"),
        translate("importsPage.tableStatus"),
      ];
      headers.forEach((header, index) => {
        if (headerLabels[index]) header.textContent = headerLabels[index];
      });
    }

    const validationSection = qsa(".mt-12.bg-surface-container-low")[0];
    if (validationSection) {
      setText("h4", translate("importsPage.validationTitle"), validationSection);
      setText("p.text-on-surface-variant.leading-relaxed", translate("importsPage.validationBody"), validationSection);
      const labels = qsa("span.text-\\[10px\\]", validationSection);
      if (labels[0]) labels[0].textContent = translate("importsPage.activeSchema");
      if (labels[1]) labels[1].textContent = translate("importsPage.databaseHealth");
      const values = qsa("span.font-bold.text-primary", validationSection);
      if (values[1]) values[1].lastChild.textContent = ` ${translate("importsPage.operational")}`;
    }
  }

  async function hydrateImports() {
    applyImportsStaticTranslations();

    const accounts = await api("/platform-accounts");
    const headingBar = qs(".mb-10.flex.justify-between.items-end");
    const uploadCard = qsa(".col-span-12.lg\\:col-span-5 .bg-surface-container-lowest")[0];
    const uploadDropzone = uploadCard ? qs(".border-2.border-dashed", uploadCard) : null;
    const uploadList = uploadCard ? qs(".mt-8.space-y-4", uploadCard) : null;
    if (uploadDropzone) {
      addClasses(uploadDropzone, "stitch-ui-upload-dropzone");
      const dropzoneIcon = uploadDropzone.firstElementChild;
      if (dropzoneIcon) {
        addClasses(dropzoneIcon, "stitch-ui-upload-dropzone-icon");
      }
    }
    if (uploadList) {
      uploadList.classList.add("max-h-[28rem]", "overflow-y-auto", "pr-2");
    }

    let controls = document.getElementById("stitch-import-controls");
    const previousUploadTargetValue = document.getElementById("stitch-upload-account-select")?.value || String(accounts[0]?.id || "");
    const previousScopeValues = qsa("[data-import-account-scope]:checked").map((item) => item.value);
    const previousUploadDateFrom = document.getElementById("stitch-import-upload-date-from")?.value || "";
    const previousUploadDateTo = document.getElementById("stitch-import-upload-date-to")?.value || "";
    if (headingBar) {
      if (!controls) {
        controls = document.createElement("div");
        controls.id = "stitch-import-controls";
        const oldControls = headingBar.querySelector(".flex.gap-3");
        if (oldControls) {
          oldControls.replaceWith(controls);
        } else {
          headingBar.appendChild(controls);
        }
      }
      controls.className = "stitch-ui-import-toolbar";
      controls.innerHTML = `
        <div class="stitch-ui-import-account-scope" data-import-account-scope-shell>
          <button type="button" class="stitch-ui-import-account-scope-button" data-import-account-scope-toggle>
            <span class="material-symbols-outlined text-lg">account_tree</span>
            <span class="text-sm font-medium text-slate-700">${translate("importsPage.viewAccountScope")}</span>
            <strong data-import-account-scope-summary>${translate("importsPage.allAccountsSelected")}</strong>
            <span class="material-symbols-outlined text-lg">expand_more</span>
          </button>
          <div class="stitch-ui-import-account-scope-menu" data-import-account-scope-menu hidden></div>
        </div>
        <div class="stitch-ui-filter-shell stitch-ui-import-date-shell" data-import-date-shell>
          <span class="material-symbols-outlined text-lg">calendar_today</span>
          <label class="text-sm font-medium text-slate-700" for="stitch-import-upload-date-from">${translate("importsPage.uploadTime")}</label>
          <input id="stitch-import-upload-date-from" type="date" class="stitch-ui-field stitch-ui-field-inline bg-transparent border-none py-0 px-1 text-sm font-medium text-on-surface focus:ring-0" value="${previousUploadDateFrom}" />
          <span class="text-slate-400 text-sm" data-import-date-separator>-</span>
          <input id="stitch-import-upload-date-to" type="date" class="stitch-ui-field stitch-ui-field-inline bg-transparent border-none py-0 px-1 text-sm font-medium text-on-surface focus:ring-0" value="${previousUploadDateTo}" />
        </div>
        <button id="stitch-refresh-imports" class="bg-surface-container-lowest text-on-surface px-6 py-2.5 rounded-md font-semibold text-sm border border-outline-variant/20 hover:bg-surface-container-low transition-all flex items-center gap-2">
          <span class="material-symbols-outlined text-lg">refresh</span>
          <span data-role="refresh-label">${translate("common.refresh")}</span>
        </button>
      `;
    }

    const scopeMenu = qs("[data-import-account-scope-menu]");
    const scopeToggle = qs("[data-import-account-scope-toggle]");
    const scopeSummary = qs("[data-import-account-scope-summary]");
    const uploadDateFromInput = qs("#stitch-import-upload-date-from");
    const uploadDateToInput = qs("#stitch-import-upload-date-to");
    const refreshLabel = qs('[data-role="refresh-label"]');
    if (refreshLabel) {
      refreshLabel.textContent = translate("common.refresh");
    }
    if (scopeMenu) {
      const selectedValues = previousScopeValues.length ? new Set(previousScopeValues) : new Set(accounts.map((item) => String(item.id)));
      scopeMenu.innerHTML = accounts
        .map((account) => `
          <label class="stitch-ui-import-account-scope-option">
            <input type="checkbox" data-import-account-scope value="${account.id}" ${selectedValues.has(String(account.id)) ? "checked" : ""} />
            <span>${escapeHtml(getAccountLabel(account))}</span>
          </label>
        `)
        .join("");
    }
    let uploadAccountSelect = null;
    let uploadTargetHint = null;
    if (uploadCard) {
      let uploadTargetShell = qs("[data-upload-target-account-shell]", uploadCard);
      if (!uploadTargetShell) {
        uploadTargetShell = document.createElement("div");
        uploadTargetShell.setAttribute("data-upload-target-account-shell", "");
        uploadTargetShell.className = "mb-5 rounded-lg border border-outline-variant/20 bg-surface-container-low/60 p-4";
        const title = qs("h3", uploadCard);
        if (title) {
          title.insertAdjacentElement("afterend", uploadTargetShell);
        } else {
          uploadCard.prepend(uploadTargetShell);
        }
      }
      uploadTargetShell.innerHTML = `
        <label class="mb-2 flex items-center gap-2 text-sm font-bold text-on-surface" for="stitch-upload-account-select">
          <span class="material-symbols-outlined text-base text-primary">upload</span>
          ${translate("importsPage.uploadTargetAccount")}
        </label>
        <select id="stitch-upload-account-select" class="w-full rounded-md border border-outline-variant/20 bg-surface-container-lowest px-3 py-2 text-sm font-semibold text-on-surface"></select>
        <p class="mt-2 text-[11px] leading-5 text-on-surface-variant" data-upload-target-hint>${translate("importsPage.uploadTargetHint")}</p>
      `;
      uploadAccountSelect = qs("#stitch-upload-account-select", uploadTargetShell);
      uploadTargetHint = qs("[data-upload-target-hint]", uploadTargetShell);
      if (uploadAccountSelect) {
        uploadAccountSelect.innerHTML = createAccountOptions(accounts);
        if (accounts.some((item) => String(item.id) === String(previousUploadTargetValue))) {
          uploadAccountSelect.value = String(previousUploadTargetValue);
        }
      }
    }
    const pendingSection = qsa(".col-span-12.lg\\:col-span-7.bg-surface-container-lowest")[0];
    const pendingTable = pendingSection ? qs("table tbody", pendingSection) : null;
    const pendingHeaders = pendingSection ? qsa("thead th", pendingSection) : [];
    const pendingFooter = pendingSection ? qs(".mt-8.flex.items-center.justify-between.pt-6", pendingSection) : null;
    const queueRefreshButton = pendingSection ? qs("button", pendingSection) : null;
    let currentImportRows = [];
    let allExceptionRows = [];
    let allOrderRows = [];
    let currentImportPage = 1;
    let currentUploadFiles = [];
    let allUploadFiles = [];
    let currentImportMode = "orders";
    let currentBatchFileNameMap = new Map();
    let currentBatchMetaMap = new Map();
    let currentUploadTimeByFileName = new Map();
    let allBatchRows = [];
    const importPageSize = 6;

    function showNoAccountState() {
      if (uploadDropzone) {
        uploadDropzone.classList.remove("cursor-pointer");
        uploadDropzone.classList.add("opacity-70");
        setText("p.font-bold", translate("common.noAccounts"), uploadDropzone);
        setText("p.text-xs", translate("settingsPage.addPlatformAccount"), uploadDropzone);
      }
      if (uploadList) {
        uploadList.innerHTML = `
          <div class="p-4 bg-surface-container-low rounded-lg text-sm text-on-surface-variant">
            ${translate("common.noAccounts")}
          </div>
        `;
      }
      if (scopeMenu) {
        scopeMenu.innerHTML = "";
      }
      if (uploadAccountSelect) {
        uploadAccountSelect.innerHTML = `<option value="">${translate("common.noAccounts")}</option>`;
        uploadAccountSelect.disabled = true;
      }
      const refreshButton = qs("#stitch-refresh-imports");
      if (refreshButton) {
        refreshButton.setAttribute("disabled", "true");
        refreshButton.classList.add("opacity-60", "cursor-not-allowed");
      }
    }

    if (accounts.length === 0) {
      showNoAccountState();
      return;
    }

    let fileInput = document.getElementById("stitch-file-input");
    if (!fileInput) {
      fileInput = document.createElement("input");
      fileInput.id = "stitch-file-input";
      fileInput.type = "file";
      fileInput.accept = ".xlsx,.xls,.csv";
      fileInput.hidden = true;
      document.body.appendChild(fileInput);
    }

    function selectVisibleImportFiles(files) {
      return files
        .slice()
        .sort((a, b) => new Date(b.uploaded_at || 0) - new Date(a.uploaded_at || 0));
    }

    function buildUploadTimeMap(files) {
      const fileMap = new Map();
      files.forEach((item) => {
        if (item?.file_name && !fileMap.has(item.file_name)) {
          fileMap.set(item.file_name, item.uploaded_at || item.created_at || "");
        }
      });
      return fileMap;
    }

    function parseDateBoundary(value, boundary) {
      if (!value) return null;
      const normalized = new Date(`${value}T${boundary === "end" ? "23:59:59.999" : "00:00:00.000"}`);
      const timestamp = normalized.getTime();
      return Number.isNaN(timestamp) ? null : timestamp;
    }

    function toTimestamp(value) {
      if (!value) return null;
      const normalized = new Date(value);
      const timestamp = normalized.getTime();
      return Number.isNaN(timestamp) ? null : timestamp;
    }

    function isWithinUploadDateRange(value, startValue, endValue) {
      if (!startValue && !endValue) {
        return true;
      }
      const timestamp = toTimestamp(value);
      if (timestamp === null) {
        return false;
      }
      const startBoundary = parseDateBoundary(startValue, "start");
      const endBoundary = parseDateBoundary(endValue, "end");
      if (startBoundary !== null && timestamp < startBoundary) {
        return false;
      }
      if (endBoundary !== null && timestamp > endBoundary) {
        return false;
      }
      return true;
    }

    function getImportRowUploadTime(item, mode) {
      if (mode === "exceptions") {
        const batchMeta = currentBatchMetaMap.get(item.batch_id);
        const fileName = batchMeta?.file_name || currentBatchFileNameMap.get(item.batch_id) || item.raw_payload?.source_file_name || "";
        return batchMeta?.uploaded_at || currentUploadTimeByFileName.get(fileName) || item.created_at || "";
      }
      const fileName = item.raw_payload?.source_file_name || "";
      return currentUploadTimeByFileName.get(fileName) || item.uploaded_at || item.created_at || item.updated_at || item.booked_at || "";
    }

    function renderImportPagination() {
      if (!pendingTable || !pendingFooter) {
        return;
      }
      addClasses(pendingFooter, "stitch-ui-pagination");

      const total = currentImportRows.length;
      const pageCount = Math.max(1, Math.ceil(total / importPageSize));
      if (currentImportPage > pageCount) {
        currentImportPage = pageCount;
      }

      const startIndex = total === 0 ? 0 : (currentImportPage - 1) * importPageSize;
      const endIndex = Math.min(startIndex + importPageSize, total);
      const pageRows = currentImportRows.slice(startIndex, endIndex);

      if (total === 0) {
        pendingTable.innerHTML = `
          <tr>
            <td colspan="5" class="py-10 px-4 text-center text-sm text-on-surface-variant">
              ${translate("common.noData")}
            </td>
          </tr>
        `;
      } else if (currentImportMode === "exceptions") {
        pendingTable.innerHTML = renderExceptionRows(pageRows, currentBatchFileNameMap);
        qsa("[data-import-exception-id]", pendingTable).forEach((button) => {
          button.addEventListener("click", async () => {
            const exceptionId = button.getAttribute("data-import-exception-id");
            const nextStatus = button.getAttribute("data-import-exception-status") || "resolved";
            button.disabled = true;
            try {
              await api(`/import-exceptions/${exceptionId}`, {
                method: "PATCH",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ status: nextStatus }),
              });
              await refreshImportPanels();
            } catch (error) {
              alert(formatRequestError(error, translate("importsPage.exceptionUpdateFailed")));
              button.disabled = false;
            }
          });
        });
      } else {
        pendingTable.innerHTML = pageRows
          .map((order) => {
            const note = order.remarks || order.product_name || translate("common.noData");
            const fileName = order.raw_payload?.source_file_name || "-";
            return `
              <tr class="bg-surface group hover:bg-surface-container-low transition-colors rounded-lg overflow-hidden">
                <td class="py-4 px-4 font-bold text-primary rounded-l-lg">${escapeHtml(fileName)}</td>
                <td class="py-4 px-4 font-semibold text-on-surface">${escapeHtml(order.customer_name || translate("dashboardPage.unnamedCustomer"))}</td>
                <td class="py-4 px-4 text-on-surface-variant italic">${escapeHtml(note)}</td>
                <td class="py-4 px-4 font-bold text-primary">${formatCurrency(order.amount, order.currency)}</td>
                <td class="py-4 px-4 rounded-r-lg">${createStatusPill(order.status)}</td>
              </tr>
            `;
          })
          .join("");
      }

      const pageButtons = Array.from({ length: pageCount }, (_, index) => index + 1)
        .map((page) => `
          <button type="button" data-import-page="${page}" class="stitch-ui-pagination-item ${page === currentImportPage ? "is-active" : ""}">
            ${page}
          </button>
        `)
        .join("");

      pendingFooter.innerHTML = `
        <p class="stitch-ui-pagination-summary max-w-xs">
          ${translate("importsPage.showingQueue", { shown: pageRows.length, total })}
        </p>
        <div class="stitch-ui-pagination-meta">
          <span class="stitch-ui-pagination-summary">${translate("importsPage.pageSummary", { current: currentImportPage, total: pageCount })}</span>
          <nav class="stitch-ui-pagination-pages">
            <button type="button" data-import-prev class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentImportPage <= 1 ? "is-disabled" : ""}" ${currentImportPage <= 1 ? "disabled" : ""}>
              <span class="material-symbols-outlined text-sm">chevron_left</span>
            </button>
            ${pageButtons}
            <button type="button" data-import-next class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentImportPage >= pageCount ? "is-disabled" : ""}" ${currentImportPage >= pageCount ? "disabled" : ""}>
              <span class="material-symbols-outlined text-sm">chevron_right</span>
            </button>
          </nav>
        </div>
      `;

      const prevButton = qs("[data-import-prev]", pendingFooter);
      if (prevButton && !prevButton.dataset.bound) {
        prevButton.dataset.bound = "true";
        prevButton.addEventListener("click", () => {
          if (currentImportPage > 1) {
            currentImportPage -= 1;
            renderImportPagination();
          }
        });
      }

      const nextButton = qs("[data-import-next]", pendingFooter);
      if (nextButton && !nextButton.dataset.bound) {
        nextButton.dataset.bound = "true";
        nextButton.addEventListener("click", () => {
          if (currentImportPage < pageCount) {
            currentImportPage += 1;
            renderImportPagination();
          }
        });
      }

      qsa("[data-import-page]", pendingFooter).forEach((button) => {
        if (button.dataset.bound) {
          return;
        }
        button.dataset.bound = "true";
        button.addEventListener("click", () => {
          const targetPage = Number(button.getAttribute("data-import-page"));
          if (!Number.isNaN(targetPage)) {
            currentImportPage = targetPage;
            renderImportPagination();
          }
        });
      });
      applyEnterpriseComponentSkin(pendingFooter);
    }

    function getUploadRangeLabel(startValue, endValue) {
      if (startValue && endValue) {
        return `${startValue} - ${endValue}`;
      }
      if (startValue) {
        return `${startValue} ${currentLanguage === "en" ? "onward" : "起"}`;
      }
      if (endValue) {
        return `${currentLanguage === "en" ? "Until" : "截至"} ${endValue}`;
      }
      return translate("importsPage.allUploadDates");
    }

    function renderFilteredImportSummary({ batches, exceptions, orders, startValue, endValue }) {
      const summaryTime = qs("[data-import-summary-time]");
      const summaryFiles = qs("[data-import-summary-files]");
      const summaryCreated = qs("[data-import-summary-created]");
      const summaryUpdated = qs("[data-import-summary-updated]");
      const summaryExceptions = qs("[data-import-summary-exceptions]");
      const summaryMessage = qs("[data-import-summary-message]");
      const createdTotal = batches.reduce((total, item) => total + Number(item.success_count || 0), 0);
      const updatedTotal = batches.reduce((total, item) => total + Number(item.update_count || 0), 0);

      if (summaryTime) {
        summaryTime.textContent = getUploadRangeLabel(startValue, endValue);
      }
      if (summaryFiles) summaryFiles.textContent = String(batches.length);
      if (summaryCreated) summaryCreated.textContent = String(createdTotal);
      if (summaryUpdated) summaryUpdated.textContent = String(updatedTotal);
      if (summaryExceptions) summaryExceptions.textContent = String(exceptions.length);
      if (summaryMessage) {
        const totalRows = batches.length + exceptions.length + orders.length;
        const message = totalRows ? translate("importsPage.summaryScope") : translate("importsPage.noFilteredData");
        summaryMessage.innerHTML = `
          <span class="material-symbols-outlined text-xs" data-icon="filter_alt">filter_alt</span>
          ${escapeHtml(message)}
        `;
      }
    }

    function applyImportFilters({ resetPage = true } = {}) {
      const selectedUploadStart = uploadDateFromInput?.value || "";
      const selectedUploadEnd = uploadDateToInput?.value || "";

      currentUploadFiles = allUploadFiles.filter((item) =>
        isWithinUploadDateRange(item.uploaded_at || item.created_at, selectedUploadStart, selectedUploadEnd),
      );
      if (uploadList) {
        uploadList.innerHTML = renderImportFileList(currentUploadFiles, uploadAccountSelect?.value || accounts[0]?.id);
      }

      const filteredExceptions = allExceptionRows.filter((item) =>
        isWithinUploadDateRange(getImportRowUploadTime(item, "exceptions"), selectedUploadStart, selectedUploadEnd),
      );
      const filteredOrders = allOrderRows.filter((item) =>
        isWithinUploadDateRange(getImportRowUploadTime(item, "orders"), selectedUploadStart, selectedUploadEnd),
      );
      const filteredBatches = allBatchRows.filter((item) =>
        isWithinUploadDateRange(getImportRowUploadTime({ batch_id: item.id, raw_payload: { source_file_name: item.file_name }, created_at: item.created_at }, "exceptions"), selectedUploadStart, selectedUploadEnd),
      );
      renderFilteredImportSummary({
        batches: filteredBatches,
        exceptions: filteredExceptions,
        orders: filteredOrders,
        startValue: selectedUploadStart,
        endValue: selectedUploadEnd,
      });
      currentImportMode = filteredExceptions.length ? "exceptions" : "orders";
      currentImportRows = currentImportMode === "exceptions" ? filteredExceptions : filteredOrders;

      if (pendingHeaders.length === 5) {
        const headerLabels = currentImportMode === "exceptions"
          ? [
              translate("importsPage.tableFileName"),
              translate("importsPage.exceptionMessage"),
              translate("importsPage.exceptionType"),
              translate("importsPage.exceptionRow"),
              translate("importsPage.tableStatus"),
            ]
          : [
              translate("importsPage.tableFileName"),
              translate("importsPage.tableClient"),
              translate("importsPage.tableDestination"),
              translate("importsPage.tableValue"),
              translate("importsPage.tableStatus"),
            ];
        pendingHeaders.forEach((header, index) => {
          if (headerLabels[index]) {
            header.textContent = headerLabels[index];
          }
        });
      }

      if (resetPage) {
        currentImportPage = 1;
      }
      renderImportPagination();
    }

    function getSelectedScopeAccountIds() {
      const selected = qsa("[data-import-account-scope]:checked").map((input) => input.value);
      if (selected.length) {
        return selected;
      }
      return accounts.map((account) => String(account.id));
    }

    function updateScopeSummary() {
      if (!scopeSummary) return;
      const selectedCount = getSelectedScopeAccountIds().length;
      scopeSummary.textContent = selectedCount === accounts.length
        ? translate("importsPage.allAccountsSelected")
        : translate("importsPage.selectedAccountCount", { count: selectedCount });
    }

    async function loadImportFiles(accountIds) {
      const ids = Array.isArray(accountIds) ? accountIds : [accountIds].filter(Boolean);
      if (!ids.length) {
        allUploadFiles = [];
        return;
      }
      const filesByAccount = await Promise.all(
        ids.map(async (accountId) => {
          const files = await api(`/platform-accounts/${accountId}/import-files`);
          return files.map((item) => ({ ...item, platform_account_id: Number(accountId) }));
        }),
      );
      allUploadFiles = selectVisibleImportFiles(filesByAccount.flat());
    }

    async function refreshImportPanels() {
      const scopeAccountIds = getSelectedScopeAccountIds();
      if (!scopeAccountIds.length) return;

      const perAccountData = await Promise.all(
        scopeAccountIds.map(async (accountId) => {
          const accountParams = `platform_account_id=${encodeURIComponent(String(accountId))}`;
          const [batches, exceptions, orders] = await Promise.all([
            api(`/import-batches?${accountParams}`),
            api(`/import-exceptions?${accountParams}`),
            api(`/orders?platform_account_id=${encodeURIComponent(String(accountId))}`),
          ]);
          return { batches, exceptions, orders };
        }),
      );
      const latestBatches = perAccountData.flatMap((item) => item.batches);
      const latestExceptions = perAccountData.flatMap((item) => item.exceptions);
      const latestOrders = perAccountData.flatMap((item) => item.orders);

      await loadImportFiles(scopeAccountIds);
      currentUploadTimeByFileName = buildUploadTimeMap(allUploadFiles);
      currentBatchFileNameMap = new Map(latestBatches.map((item) => [item.id, item.file_name]));
      currentBatchMetaMap = new Map(
        latestBatches.map((item) => [
          item.id,
          {
            file_name: item.file_name,
            uploaded_at: item.uploaded_at || currentUploadTimeByFileName.get(item.file_name) || item.created_at || "",
          },
        ]),
      );

      const scopedExceptions = latestExceptions
        .sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
      const scopedOrders = latestOrders.sort((a, b) => new Date(b.updated_at || b.booked_at || 0) - new Date(a.updated_at || a.booked_at || 0));

      allBatchRows = latestBatches;
      allExceptionRows = scopedExceptions;
      allOrderRows = scopedOrders;

      applyImportFilters({ resetPage: true });
    }

    async function uploadSelectedFile(file) {
      const accountId = uploadAccountSelect?.value || accounts[0]?.id;
      if (!accountId || !file) return;
      const formData = new FormData();
      formData.append("file", file);

      if (uploadDropzone) {
        setText("p.font-bold", translate("importsPage.uploading", { name: file.name }), uploadDropzone);
      }

      await api(`/platform-accounts/${accountId}/upload-order-file`, {
        method: "POST",
        body: formData,
      });

      if (uploadDropzone) {
        setText("p.font-bold", translate("importsPage.uploadHintTitle"), uploadDropzone);
      }

      await refreshImportPanels();
    }

    if (uploadDropzone && !uploadDropzone.dataset.bound) {
      uploadDropzone.dataset.bound = "true";
      uploadDropzone.addEventListener("click", () => fileInput.click());
      uploadDropzone.addEventListener("dragover", (event) => {
        event.preventDefault();
        uploadDropzone.classList.add("border-primary");
      });
      uploadDropzone.addEventListener("dragleave", () => {
        uploadDropzone.classList.remove("border-primary");
      });
      uploadDropzone.addEventListener("drop", async (event) => {
        event.preventDefault();
        uploadDropzone.classList.remove("border-primary");
        const file = event.dataTransfer?.files?.[0];
        if (file) {
          try {
            await uploadSelectedFile(file);
          } catch (error) {
            const message = splitRequestErrorMessage(error, translate("common.uploadFailed"));
            showSystemToast({
              tone: "warning",
              icon: "inventory_2",
              title: message.title,
              body: message.body,
              container: uploadCard,
            });
          }
        }
      });
    }

    if (!fileInput.dataset.bound) {
      fileInput.dataset.bound = "true";
      fileInput.addEventListener("change", async () => {
        const file = fileInput.files?.[0];
        if (file) {
          try {
            await uploadSelectedFile(file);
          } catch (error) {
            const message = splitRequestErrorMessage(error, translate("common.uploadFailed"));
            showSystemToast({
              tone: "warning",
              icon: "inventory_2",
              title: message.title,
              body: message.body,
              container: uploadCard,
            });
          }
        }
        fileInput.value = "";
      });
    }

    document.onclick = async (event) => {
      const processButton = event.target.closest("[data-run-sync-file]");
      if (processButton) {
        const accountId = processButton.getAttribute("data-platform-account-id");
        const fileName = processButton.getAttribute("data-run-sync-file");
        const filePath = processButton.getAttribute("data-run-sync-file-path");
        if (!accountId || !fileName) return;
        processButton.textContent = translate("common.processing");
        try {
          await api("/sync-jobs/run-file", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              platform_account_id: Number(accountId),
              file_name: fileName,
              file_path: filePath || undefined,
              trigger_mode: "manual",
            }),
          });
          await refreshImportPanels();
        } catch (error) {
          processButton.textContent = getImportUiText("importAction");
          const message = splitRequestErrorMessage(error, translate("common.requestFailed"));
          showSystemToast({
            tone: "warning",
            icon: "sync_problem",
            title: message.title,
            body: message.body,
          });
          return;
        }
        processButton.textContent = getImportUiText("importAction");
        return;
      }

      const analysisButton = event.target.closest("[data-show-import-analysis]");
      if (analysisButton) {
        const fileName = analysisButton.getAttribute("data-show-import-analysis");
        const targetFile = currentUploadFiles.find((item) => item.file_name === fileName);
        if (targetFile) {
          openImportAnalysisModal(targetFile);
        }
        return;
      }

      const refreshButton = event.target.closest("#stitch-refresh-imports");
      if (refreshButton) {
        await refreshImportPanels();
      }
    };

    if (scopeToggle && !scopeToggle.dataset.bound) {
      scopeToggle.dataset.bound = "true";
      scopeToggle.addEventListener("click", () => {
        if (scopeMenu) {
          scopeMenu.hidden = !scopeMenu.hidden;
        }
      });
    }

    qsa("[data-import-account-scope]").forEach((input) => {
      if (input.dataset.bound) return;
      input.dataset.bound = "true";
      input.addEventListener("change", async () => {
        updateScopeSummary();
        await refreshImportPanels();
      });
    });

    if (uploadAccountSelect && !uploadAccountSelect.dataset.bound) {
      uploadAccountSelect.dataset.bound = "true";
      uploadAccountSelect.addEventListener("change", () => {
        if (uploadTargetHint) {
          const account = accounts.find((item) => String(item.id) === String(uploadAccountSelect.value));
          uploadTargetHint.textContent = account
            ? `${translate("importsPage.uploadTargetHint")} ${getAccountLabel(account)}`
            : translate("importsPage.uploadTargetHint");
        }
      });
    }

    if (uploadDateFromInput && !uploadDateFromInput.dataset.bound) {
      uploadDateFromInput.dataset.bound = "true";
      uploadDateFromInput.addEventListener("change", () => {
        applyImportFilters({ resetPage: true });
      });
    }

    if (uploadDateToInput && !uploadDateToInput.dataset.bound) {
      uploadDateToInput.dataset.bound = "true";
      uploadDateToInput.addEventListener("change", () => {
        applyImportFilters({ resetPage: true });
      });
    }

    if (queueRefreshButton && !queueRefreshButton.dataset.bound) {
      queueRefreshButton.dataset.bound = "true";
      queueRefreshButton.addEventListener("click", refreshImportPanels);
    }

    updateScopeSummary();
    uploadAccountSelect?.dispatchEvent(new Event("change"));
    await refreshImportPanels();
  }

  function normalizeServiceText(order) {
    return String(order.service_type || order.visa_option || order.product_name || "").trim();
  }

  function getFulfillmentCategory(order) {
    const text = `${normalizeServiceText(order)} ${order.product_name || ""}`.toLowerCase();
    if (
      order.visa_option ||
      text.includes("visa") ||
      text.includes("签") ||
      text.includes("簽")
    ) {
      return "visa";
    }
    if (
      text.includes("vip") ||
      text.includes("通关") ||
      text.includes("通關") ||
      text.includes("快通") ||
      text.includes("优通") ||
      text.includes("優通") ||
      text.includes("fast") ||
      text.includes("clearance")
    ) {
      return "fast_track";
    }
    return "other";
  }

  function getFulfillmentServiceLabel(order) {
    const serviceText = normalizeServiceText(order);
    if (serviceText) {
      return serviceText;
    }
    const category = getFulfillmentCategory(order);
    if (category === "visa") return translate("fulfillmentPage.typeVisa");
    if (category === "fast_track") return translate("fulfillmentPage.typeFastTrack");
    return translate("fulfillmentPage.unknownService");
  }

  function getFulfillmentStatusValue(order) {
    return (
      order.fulfillment?.status ||
      order.fulfillment_status ||
      order.status ||
      translate("fulfillmentPage.statusPending")
    );
  }

  function formatCompactDateTime(value) {
    if (!value) return "";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return String(value);
    return new Intl.DateTimeFormat(getCurrentLocale(), {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    }).format(date);
  }

  function getFulfillmentSchedule(order) {
    const values = [
      order.visa_valid_from ? formatTravelDate(order.visa_valid_from) : "",
      order.arrival_date ? formatCompactDateTime(`${order.arrival_date}T${order.arrival_time || "00:00"}`) : "",
      order.departure_date ? formatCompactDateTime(`${order.departure_date}T${order.departure_time || "00:00"}`) : "",
      order.travel_date ? formatTravelDate(order.travel_date) : "",
    ].filter(Boolean);
    return values[0] || translate("fulfillmentPage.noSchedule");
  }

  function getFulfillmentRoute(order) {
    const routeParts = [
      order.service_direction || "",
      order.airport_code || order.airport_name || "",
      order.flight_number || order.flights?.[0]?.flight_number || "",
    ].filter(Boolean);
    return routeParts.join(" / ") || translate("fulfillmentPage.noRoute");
  }

  function getFulfillmentTraveler(order) {
    const traveler =
      order.travelers?.[0]?.passport_name ||
      order.travelers?.[0]?.name ||
      order.customer_name ||
      translate("fulfillmentPage.noTraveler");
    const contact =
      order.contact_value ||
      order.phone ||
      order.email ||
      translate("fulfillmentPage.noContact");
    return { traveler, contact };
  }

  function buildFulfillmentSearchIndex(order) {
    const travelerNames = (order.travelers || [])
      .flatMap((item) => [item.name, item.passport_name, item.nationality])
      .filter(Boolean)
      .join(" ");
    const flightValues = (order.flights || [])
      .flatMap((item) => [item.flight_number, item.airport_code, item.airport_name])
      .filter(Boolean)
      .join(" ");
    return [
      order.platform_order_id,
      order.supplier_order_id,
      order.product_name,
      order.package_name,
      order.customer_name,
      order.contact_value,
      order.phone,
      order.email,
      order.airport_code,
      order.airport_name,
      order.flight_number,
      order.service_type,
      order.visa_option,
      travelerNames,
      flightValues,
    ]
      .filter(Boolean)
      .join(" ")
      .toLowerCase();
  }

  async function hydrateFulfillment() {
    setPlaceholder('header input[type="text"]', translate("fulfillmentPage.searchPlaceholder"));
    setText("[data-fulfillment-title]", translate("fulfillmentPage.title"));
    setText("[data-fulfillment-subtitle]", translate("fulfillmentPage.subtitle"));
    setText("[data-fulfillment-refresh-label]", translate("fulfillmentPage.refresh"));

    setText('[data-fulfillment-kpi-label="all"]', translate("fulfillmentPage.kpiAll"));
    setText('[data-fulfillment-kpi-note="all"]', translate("fulfillmentPage.kpiAllNote"));
    setText('[data-fulfillment-kpi-label="fastTrack"]', translate("fulfillmentPage.kpiFastTrack"));
    setText('[data-fulfillment-kpi-note="fastTrack"]', translate("fulfillmentPage.kpiFastTrackNote"));
    setText('[data-fulfillment-kpi-label="visa"]', translate("fulfillmentPage.kpiVisa"));
    setText('[data-fulfillment-kpi-note="visa"]', translate("fulfillmentPage.kpiVisaNote"));
    setText('[data-fulfillment-kpi-label="pending"]', translate("fulfillmentPage.kpiPending"));
    setText('[data-fulfillment-kpi-note="pending"]', translate("fulfillmentPage.kpiPendingNote"));

    setText('[data-fulfillment-filter-label="keyword"]', translate("fulfillmentPage.filterKeyword"));
    setText('[data-fulfillment-filter-label="flightDate"]', translate("fulfillmentPage.filterFlightDate"));
    setText('[data-fulfillment-filter-label="platform"]', translate("fulfillmentPage.filterPlatform"));
    setText('[data-fulfillment-filter-label="type"]', translate("fulfillmentPage.filterType"));
    setText('[data-fulfillment-filter-label="status"]', translate("fulfillmentPage.filterStatus"));
    setText("[data-fulfillment-reset]", translate("fulfillmentPage.reset"));
    setText("[data-fulfillment-table-title]", translate("fulfillmentPage.tableTitle"));
    setText("[data-fulfillment-table-subtitle]", translate("fulfillmentPage.tableSubtitle"));
    setText('[data-fulfillment-heading="order"]', translate("fulfillmentPage.tableOrder"));
    setText('[data-fulfillment-heading="service"]', translate("fulfillmentPage.tableService"));
    setText('[data-fulfillment-heading="schedule"]', translate("fulfillmentPage.tableSchedule"));
    setText('[data-fulfillment-heading="route"]', translate("fulfillmentPage.tableRoute"));
    setText('[data-fulfillment-heading="traveler"]', translate("fulfillmentPage.tableTraveler"));
    setText('[data-fulfillment-heading="status"]', translate("fulfillmentPage.tableStatus"));
    setText('[data-fulfillment-heading="action"]', translate("fulfillmentPage.tableAction"));

    const keywordInput = qs("#fulfillment-keyword-filter");
    const flightDateFromInput = qs("#fulfillment-flight-date-from");
    const flightDateToInput = qs("#fulfillment-flight-date-to");
    const platformSelect = qs("#fulfillment-platform-filter");
    const typeSelect = qs("#fulfillment-type-filter");
    const statusSelect = qs("#fulfillment-status-filter");
    const resetButton = qs("#fulfillment-reset");
    const refreshButton = qs("[data-fulfillment-refresh]");
    const tbody = qs("[data-fulfillment-body]");
    const paginationContainer = qs("[data-fulfillment-pagination]");

    if (keywordInput) {
      keywordInput.placeholder = translate("fulfillmentPage.filterKeywordPlaceholder");
    }
    if (typeSelect) {
      typeSelect.innerHTML = `
        <option value="">${translate("fulfillmentPage.allServices")}</option>
        <option value="fast_track">${translate("fulfillmentPage.typeFastTrack")}</option>
        <option value="visa">${translate("fulfillmentPage.typeVisa")}</option>
        <option value="other">${translate("fulfillmentPage.typeOther")}</option>
      `;
    }

    let orders = [];
    let filteredOrders = [];
    let visibleOrders = [];
    let currentPage = 1;
    const pageSize = 10;

    function renderKpis(nextOrders) {
      const fastTrackCount = nextOrders.filter((item) => getFulfillmentCategory(item) === "fast_track").length;
      const visaCount = nextOrders.filter((item) => getFulfillmentCategory(item) === "visa").length;
      const pendingCount = nextOrders.filter((item) => {
        const status = String(getFulfillmentStatusValue(item)).toLowerCase();
        return !status.includes("confirm") && !status.includes("complete") && !status.includes("issued");
      }).length;

      const kpiValues = {
        all: nextOrders.length,
        fastTrack: fastTrackCount,
        visa: visaCount,
        pending: pendingCount,
      };

      Object.entries(kpiValues).forEach(([key, value]) => {
        const node = qs(`[data-fulfillment-kpi-value="${key}"]`);
        if (node) {
          node.textContent = String(value);
        }
      });
    }

    function buildPlatformOptions(nextOrders) {
      if (!platformSelect) {
        return;
      }
      const options = Array.from(new Set(nextOrders.map((item) => item.source_platform).filter(Boolean))).sort();
      platformSelect.innerHTML = `
        <option value="">${translate("fulfillmentPage.allPlatforms")}</option>
        ${options.map((item) => `<option value="${escapeHtml(item)}">${escapeHtml(item)}</option>`).join("")}
      `;
    }

    function buildStatusOptions(nextOrders) {
      if (!statusSelect) {
        return;
      }
      const options = Array.from(new Set(nextOrders.map((item) => getFulfillmentStatusValue(item)).filter(Boolean))).sort();
      statusSelect.innerHTML = `
        <option value="">${translate("fulfillmentPage.allStatuses")}</option>
        ${options.map((item) => `<option value="${escapeHtml(item)}">${escapeHtml(getStatusLabel(item))}</option>`).join("")}
      `;
    }

    function renderPagination(total) {
      if (!paginationContainer) {
        return;
      }
      addClasses(paginationContainer, "stitch-ui-pagination");
      const pageCount = Math.max(1, Math.ceil(total / pageSize));
      if (currentPage > pageCount) {
        currentPage = pageCount;
      }

      const startIndex = total === 0 ? 0 : (currentPage - 1) * pageSize;
      const endIndex = Math.min(startIndex + pageSize, total);
      const shownRange = total === 0 ? "0-0" : `${startIndex + 1}-${endIndex}`;
      const buttons = Array.from({ length: pageCount }, (_, index) => index + 1)
        .map((page) => `
          <button type="button" data-fulfillment-page="${page}" class="stitch-ui-pagination-item ${page === currentPage ? "is-active" : ""}">
            ${page}
          </button>
        `)
        .join("");

      paginationContainer.innerHTML = `
        <p class="stitch-ui-pagination-summary">${translate("fulfillmentPage.showing", { range: shownRange, total })}</p>
        <div class="stitch-ui-pagination-meta">
          <span class="stitch-ui-pagination-summary">${translate("fulfillmentPage.pageSummary", { current: currentPage, total: pageCount })}</span>
          <div class="stitch-ui-pagination-pages">
            <button type="button" data-fulfillment-prev class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentPage <= 1 ? "is-disabled" : ""}" ${currentPage <= 1 ? "disabled" : ""}>
              <span class="material-symbols-outlined text-sm">chevron_left</span>
            </button>
            ${buttons}
            <button type="button" data-fulfillment-next class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentPage >= pageCount ? "is-disabled" : ""}" ${currentPage >= pageCount ? "disabled" : ""}>
              <span class="material-symbols-outlined text-sm">chevron_right</span>
            </button>
          </div>
        </div>
      `;

      const prevButton = qs("[data-fulfillment-prev]", paginationContainer);
      if (prevButton) {
        prevButton.onclick = () => {
          if (currentPage > 1) {
            currentPage -= 1;
            renderRows(filteredOrders);
          }
        };
      }

      const nextButton = qs("[data-fulfillment-next]", paginationContainer);
      if (nextButton) {
        nextButton.onclick = () => {
          if (currentPage < pageCount) {
            currentPage += 1;
            renderRows(filteredOrders);
          }
        };
      }

      qsa("[data-fulfillment-page]", paginationContainer).forEach((button) => {
        button.onclick = () => {
          const nextPage = Number(button.getAttribute("data-fulfillment-page"));
          if (!Number.isNaN(nextPage)) {
            currentPage = nextPage;
            renderRows(filteredOrders);
          }
        };
      });
      applyEnterpriseComponentSkin(paginationContainer);
    }

    function renderRows(nextOrders) {
      if (!tbody) {
        return;
      }

      const startIndex = nextOrders.length === 0 ? 0 : (currentPage - 1) * pageSize;
      const endIndex = Math.min(startIndex + pageSize, nextOrders.length);
      visibleOrders = nextOrders.slice(startIndex, endIndex);

      if (visibleOrders.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan="8" class="px-4 py-12 text-center text-sm text-on-surface-variant">
              ${translate("fulfillmentPage.empty")}
            </td>
          </tr>
        `;
        renderPagination(nextOrders.length);
        return;
      }

      tbody.innerHTML = visibleOrders
        .map((order, index) => {
          const traveler = getFulfillmentTraveler(order);
          const serviceLabel = getFulfillmentServiceLabel(order);
          const subService = order.visa_option || order.package_name || order.product_name || "-";
          const route = getFulfillmentRoute(order);
          const travelerCount = order.travelers?.length || order.pax || order.quantity || "-";
          const rowTone = index % 2 === 1 ? "bg-surface-container-low/40" : "";
          return `
            <tr class="${rowTone} transition-colors hover:bg-surface-container-low" data-fulfillment-index="${index}">
              <td class="px-4 py-4 align-top">
                <p class="font-semibold text-primary">${escapeHtml(order.platform_order_id || "-")}</p>
                <p class="mt-1 text-xs text-slate-500">${escapeHtml(order.source_platform || "-")}</p>
              </td>
              <td class="px-4 py-4 align-top">
                <p class="font-semibold text-on-surface">${escapeHtml(serviceLabel)}</p>
                <p class="mt-1 text-xs text-slate-500">${escapeHtml(subService)}</p>
              </td>
              <td class="px-4 py-4 align-top">
                <p class="font-medium text-on-surface">${escapeHtml(getFulfillmentSchedule(order))}</p>
                <p class="mt-1 text-xs text-slate-500">${escapeHtml(order.source_file_name || "-")}</p>
              </td>
              <td class="px-4 py-4 align-top">
                <p class="font-medium text-on-surface">${escapeHtml(route)}</p>
                <p class="mt-1 text-xs text-slate-500">${escapeHtml(String(travelerCount))}</p>
              </td>
              <td class="px-4 py-4 align-top">
                <p class="font-medium text-on-surface">${escapeHtml(traveler.traveler)}</p>
                <p class="mt-1 text-xs text-slate-500">${escapeHtml(traveler.contact)}</p>
              </td>
              <td class="px-4 py-4 align-top">${createStatusPill(getFulfillmentStatusValue(order))}</td>
              <td class="px-4 py-4 text-right align-top">
                <button type="button" class="rounded-md border border-outline-variant/20 px-3 py-1.5 text-xs font-semibold text-primary transition-colors hover:bg-surface-container-low" data-fulfillment-view="${index}">
                  ${translate("fulfillmentPage.actionView")}
                </button>
              </td>
            </tr>
          `;
        })
        .join("");

      renderPagination(nextOrders.length);
    }

    function applyFilters() {
      const keyword = (keywordInput?.value || "").trim().toLowerCase();
      const flightDateFrom = flightDateFromInput?.value || "";
      const flightDateTo = flightDateToInput?.value || "";
      const platform = platformSelect?.value || "";
      const serviceType = typeSelect?.value || "";
      const status = statusSelect?.value || "";

      filteredOrders = orders.filter((order) => {
        if (platform && order.source_platform !== platform) {
          return false;
        }
        if (serviceType && getFulfillmentCategory(order) !== serviceType) {
          return false;
        }
        if (status && getFulfillmentStatusValue(order) !== status) {
          return false;
        }
        if (keyword && !buildFulfillmentSearchIndex(order).includes(keyword)) {
          return false;
        }
        return true;
      });

      currentPage = 1;
      renderKpis(filteredOrders);
      renderRows(filteredOrders);
    }

    async function loadFulfillmentOrders() {
      const allOrders = await getOrdersSnapshot(500);
      orders = allOrders
        .filter((order) => {
          return Boolean(
            order.service_type ||
              order.visa_option ||
              order.service_direction ||
              order.airport_code ||
              order.airport_name ||
              order.flight_number ||
              order.fulfillment_status ||
              order.flights?.length ||
              order.travelers?.length ||
              order.fulfillment,
          );
        })
        .sort((a, b) => new Date(b.updated_at || b.booked_at || 0) - new Date(a.updated_at || a.booked_at || 0));

      buildPlatformOptions(orders);
      buildStatusOptions(orders);
      applyFilters();
    }

    if (keywordInput) {
      keywordInput.oninput = () => applyFilters();
    }
    if (platformSelect) {
      platformSelect.onchange = () => applyFilters();
    }
    if (typeSelect) {
      typeSelect.onchange = () => applyFilters();
    }
    if (statusSelect) {
      statusSelect.onchange = () => applyFilters();
    }
    if (resetButton) {
      resetButton.onclick = () => {
        if (keywordInput) keywordInput.value = "";
        if (platformSelect) platformSelect.value = "";
        if (typeSelect) typeSelect.value = "";
        if (statusSelect) statusSelect.value = "";
        applyFilters();
      };
    }
    if (refreshButton) {
      refreshButton.onclick = async () => {
        await loadFulfillmentOrders();
      };
    }
    if (tbody) {
      tbody.onclick = (event) => {
        const actionButton = event.target.closest("[data-fulfillment-view]");
        const row = event.target.closest("[data-fulfillment-index]");
        const target = actionButton || row;
        if (!target) {
          return;
        }
        const index = Number(target.getAttribute(actionButton ? "data-fulfillment-view" : "data-fulfillment-index"));
        const order = visibleOrders[index];
        if (order) {
          openOrderDetailModal(order);
        }
      };
    }

    await loadFulfillmentOrders();
  }

  function getFulfillmentCategory(order) {
    const text = `${normalizeServiceText(order)} ${order.product_name || ""}`.toLowerCase();
    if (
      order.visa_option ||
      text.includes("visa") ||
      text.includes("签证") ||
      text.includes("簽證") ||
      text.includes("电子签") ||
      text.includes("電子簽") ||
      text.includes("e-visa")
    ) {
      return "visa";
    }
    if (
      text.includes("vip") ||
      text.includes("通关") ||
      text.includes("通關") ||
      text.includes("快速通关") ||
      text.includes("快速通關") ||
      text.includes("优先通关") ||
      text.includes("優先通關") ||
      text.includes("优速通") ||
      text.includes("優速通") ||
      text.includes("机场") ||
      text.includes("機場") ||
      text.includes("fast") ||
      text.includes("clearance")
    ) {
      return "fast_track";
    }
    return "other";
  }

  function isFulfillmentCandidate(order) {
    return (
      getFulfillmentCategory(order) !== "other" ||
      Boolean(
        order.service_type ||
          order.visa_option ||
          order.service_direction ||
          order.airport_code ||
          order.airport_name ||
          order.flight_number ||
          order.fulfillment_status ||
          order.flights?.length ||
          order.travelers?.length ||
          order.fulfillment,
      )
    );
  }

  function getFulfillmentServiceLabel(order) {
    const serviceText = normalizeServiceText(order);
    if (serviceText) {
      return serviceText;
    }
    const category = getFulfillmentCategory(order);
    if (category === "visa") return translate("fulfillmentPage.typeVisa");
    if (category === "fast_track") return translate("fulfillmentPage.typeFastTrack");
    return translate("fulfillmentPage.unknownService");
  }

  function getFulfillmentStatusValue(order) {
    return (
      order.fulfillment?.status ||
      order.fulfillment_status ||
      order.status ||
      translate("fulfillmentPage.statusPending")
    );
  }

  function parseRouteHints(order) {
    const text = `${order.product_name || ""} ${order.package_name || ""}`;
    const direction =
      order.service_direction ||
      (text.includes("入境") ? translate("fulfillmentPage.routeDirectionInbound") : "") ||
      (text.includes("出境") ? translate("fulfillmentPage.routeDirectionOutbound") : "") ||
      translate("fulfillmentPage.routeDirectionUnknown");
    const airportCodeMatch = text.match(/\b([A-Z]{3})\b/);
    const airport =
      order.airport_code ||
      order.airport_name ||
      airportCodeMatch?.[1] ||
      translate("fulfillmentPage.routeAirportPending");
    return { direction, airport };
  }

  function getFulfillmentTraveler(order) {
    const firstTraveler = order.travelers?.[0];
    const traveler =
      firstTraveler?.passport_name ||
      firstTraveler?.name ||
      order.customer_name ||
      translate("fulfillmentPage.noTraveler");
    const contact =
      order.contact_value ||
      order.phone ||
      order.email ||
      translate("fulfillmentPage.noContact");
    return { traveler, contact, nationality: firstTraveler?.nationality || order.customer_nationality || "-" };
  }

  function getTravelerCount(order) {
    return order.travelers?.length || order.pax || order.quantity || 1;
  }

  function getFastTrackSchedule(order) {
    const flightNumber = order.flight_number || order.flights?.[0]?.flight_number || "";
    const flightDate = order.arrival_date || order.departure_date || order.travel_date || "";
    const departureTime = order.departure_time || "";
    const arrivalTime = order.arrival_time || "";

    const primary = flightNumber || translate("fulfillmentPage.flightPending");
    const secondaryParts = [];

    if (flightDate) {
      secondaryParts.push(formatTravelDate(flightDate));
    }
    if (departureTime || arrivalTime) {
      secondaryParts.push(`${departureTime || "--:--"} - ${arrivalTime || "--:--"}`);
    }

    return {
      primary,
      secondary: secondaryParts.join(" / ") || formatBookedAt(order.booked_at),
    };
  }

  function getVisaSchedule(order) {
    const primary =
      (order.visa_valid_from && `${translate("fulfillmentPage.timelineValidFrom")} ${formatTravelDate(order.visa_valid_from)}`) ||
      (order.travel_date && `${translate("fulfillmentPage.timelineTravel")} ${formatTravelDate(order.travel_date)}`) ||
      translate("fulfillmentPage.noSchedule");
    const detailParts = [
      order.visa_submission_date
        ? `${translate("fulfillmentPage.timelineSubmission")} ${formatTravelDate(order.visa_submission_date)}`
        : "",
      order.visa_issuance_date
        ? `${translate("fulfillmentPage.timelineIssued")} ${formatTravelDate(order.visa_issuance_date)}`
        : "",
      !order.visa_submission_date && !order.visa_issuance_date && order.booked_at
        ? `${translate("fulfillmentPage.timelineBooked")} ${formatBookedAt(order.booked_at)}`
        : "",
    ].filter(Boolean);
    return { primary, secondary: detailParts.join(" / ") || "-" };
  }

  function buildFulfillmentSearchIndex(order) {
    const travelerNames = (order.travelers || [])
      .flatMap((item) => [item.name, item.passport_name, item.nationality])
      .filter(Boolean)
      .join(" ");
    const flightValues = (order.flights || [])
      .flatMap((item) => [item.flight_number, item.airport_code, item.airport_name])
      .filter(Boolean)
      .join(" ");
    return [
      order.platform_order_id,
      order.supplier_order_id,
      order.product_name,
      order.package_name,
      order.customer_name,
      order.contact_value,
      order.phone,
      order.email,
      order.airport_code,
      order.airport_name,
      order.flight_number,
      order.service_type,
      order.visa_option,
      travelerNames,
      flightValues,
    ]
      .filter(Boolean)
      .join(" ")
      .toLowerCase();
  }

  async function hydrateFulfillment() {
    setPlaceholder('header input[type="text"]', translate("fulfillmentPage.searchPlaceholder"));
    setText("[data-fulfillment-title]", translate("fulfillmentPage.title"));
    setText("[data-fulfillment-subtitle]", translate("fulfillmentPage.subtitle"));
    setText("[data-fulfillment-refresh-label]", translate("fulfillmentPage.refresh"));
    setText("[data-fulfillment-export-label]", translate("fulfillmentPage.exportCsv"));
    setText('[data-fulfillment-kpi-label="all"]', translate("fulfillmentPage.kpiAll"));
    setText('[data-fulfillment-kpi-note="all"]', translate("fulfillmentPage.kpiAllNote"));
    setText('[data-fulfillment-kpi-label="fastTrack"]', translate("fulfillmentPage.kpiFastTrack"));
    setText('[data-fulfillment-kpi-note="fastTrack"]', translate("fulfillmentPage.kpiFastTrackNote"));
    setText('[data-fulfillment-kpi-label="visa"]', translate("fulfillmentPage.kpiVisa"));
    setText('[data-fulfillment-kpi-note="visa"]', translate("fulfillmentPage.kpiVisaNote"));
    setText('[data-fulfillment-kpi-label="pending"]', translate("fulfillmentPage.kpiPending"));
    setText('[data-fulfillment-kpi-note="pending"]', translate("fulfillmentPage.kpiPendingNote"));
    setText('[data-fulfillment-filter-label="keyword"]', translate("fulfillmentPage.filterKeyword"));
    setText('[data-fulfillment-filter-label="flightDate"]', translate("fulfillmentPage.filterFlightDate"));
    setText('[data-fulfillment-filter-label="platform"]', translate("fulfillmentPage.filterPlatform"));
    setText('[data-fulfillment-filter-label="type"]', translate("fulfillmentPage.filterType"));
    setText('[data-fulfillment-filter-label="status"]', translate("fulfillmentPage.filterStatus"));
    setText("[data-fulfillment-reset]", translate("fulfillmentPage.reset"));
    setText("[data-fulfillment-mode-caption]", translate("fulfillmentPage.modeCaption"));
    setText("[data-fulfillment-mode-title]", translate("fulfillmentPage.modeTitle"));
    setText("[data-fulfillment-mode-subtitle]", translate("fulfillmentPage.modeSubtitle"));
    setText('[data-fulfillment-focus-label="primary"]', translate("fulfillmentPage.focusPrimary"));
    setText('[data-fulfillment-focus-label="fields"]', translate("fulfillmentPage.focusFields"));
    setText('[data-fulfillment-focus-label="ops"]', translate("fulfillmentPage.focusOps"));

    const keywordInput = qs("#fulfillment-keyword-filter");
    const flightDateFromInput = qs("#fulfillment-flight-date-from");
    const flightDateToInput = qs("#fulfillment-flight-date-to");
    const platformSelect = qs("#fulfillment-platform-filter");
    const typeSelect = qs("#fulfillment-type-filter");
    const statusSelect = qs("#fulfillment-status-filter");
    const resetButton = qs("#fulfillment-reset");
    const refreshButton = qs("[data-fulfillment-refresh]");
    const exportButton = qs("[data-fulfillment-export]");
    const tbody = qs("[data-fulfillment-body]");
    const paginationContainer = qs("[data-fulfillment-pagination]");
    const tabs = qsa("[data-fulfillment-mode]");
    const tableTitle = qs("[data-fulfillment-table-title]");
    const tableSubtitle = qs("[data-fulfillment-table-subtitle]");
    const headingOrder = qs('[data-fulfillment-heading="order"]');
    const headingService = qs('[data-fulfillment-heading="service"]');
    const headingSchedule = qs('[data-fulfillment-heading="schedule"]');
    const headingTime = qs('[data-fulfillment-heading="time"]');
    const headingRoute = qs('[data-fulfillment-heading="route"]');
    const headingTraveler = qs('[data-fulfillment-heading="traveler"]');
    const headingStatus = qs('[data-fulfillment-heading="status"]');
    const headingAction = qs('[data-fulfillment-heading="action"]');

    if (exportButton) {
      exportButton.classList.toggle("hidden", !hasPermission("orders.export"));
    }

    if (keywordInput) {
      keywordInput.placeholder = translate("fulfillmentPage.filterKeywordPlaceholder");
    }
    if (typeSelect) {
      typeSelect.innerHTML = `
        <option value="">${translate("fulfillmentPage.allServices")}</option>
        <option value="fast_track">${translate("fulfillmentPage.typeFastTrack")}</option>
        <option value="visa">${translate("fulfillmentPage.typeVisa")}</option>
        <option value="other">${translate("fulfillmentPage.typeOther")}</option>
      `;
    }
    if (tabs.length) {
      const labels = {
        all: translate("fulfillmentPage.modeAll"),
        fast_track: translate("fulfillmentPage.modeFastTrack"),
        visa: translate("fulfillmentPage.modeVisa"),
      };
      tabs.forEach((tab) => {
        const mode = tab.getAttribute("data-fulfillment-mode");
        if (mode && labels[mode]) {
          tab.textContent = labels[mode];
        }
      });
    }

    let orders = [];
    let filteredOrders = [];
    let visibleOrders = [];
    let currentPage = 1;
    let currentMode = "all";
    const pageSize = 10;

    function applyModeCards() {
      const map = {
        all: {
          title: translate("fulfillmentPage.tableTitle"),
          subtitle: translate("fulfillmentPage.tableSubtitle"),
          primary: translate("fulfillmentPage.focusAllPrimary"),
          fields: translate("fulfillmentPage.focusAllFields"),
          ops: translate("fulfillmentPage.focusAllOps"),
          service: translate("fulfillmentPage.tableService"),
          schedule: translate("fulfillmentPage.tableFlightDate"),
          time: translate("fulfillmentPage.tableDepartureArrival"),
          route: translate("fulfillmentPage.tableRoute"),
          traveler: translate("fulfillmentPage.tableTraveler"),
        },
        fast_track: {
          title: translate("fulfillmentPage.tableFastTrackTitle"),
          subtitle: translate("fulfillmentPage.tableFastTrackSubtitle"),
          primary: translate("fulfillmentPage.focusFastPrimary"),
          fields: translate("fulfillmentPage.focusFastFields"),
          ops: translate("fulfillmentPage.focusFastOps"),
          service: translate("fulfillmentPage.tableFastService"),
          schedule: translate("fulfillmentPage.tableFlightDate"),
          time: translate("fulfillmentPage.tableDepartureArrival"),
          route: translate("fulfillmentPage.tableFastRoute"),
          traveler: translate("fulfillmentPage.tableFastTraveler"),
        },
        visa: {
          title: translate("fulfillmentPage.tableVisaTitle"),
          subtitle: translate("fulfillmentPage.tableVisaSubtitle"),
          primary: translate("fulfillmentPage.focusVisaPrimary"),
          fields: translate("fulfillmentPage.focusVisaFields"),
          ops: translate("fulfillmentPage.focusVisaOps"),
          service: translate("fulfillmentPage.tableVisaService"),
          schedule: translate("fulfillmentPage.tableVisaDate"),
          time: translate("fulfillmentPage.tableVisaTimeline"),
          route: translate("fulfillmentPage.tableVisaRoute"),
          traveler: translate("fulfillmentPage.tableVisaTraveler"),
        },
      };
      const current = map[currentMode];
      if (tableTitle) tableTitle.textContent = current.title;
      if (tableSubtitle) tableSubtitle.textContent = current.subtitle;
      if (headingOrder) headingOrder.textContent = translate("fulfillmentPage.tableOrder");
      if (headingService) headingService.textContent = current.service;
      if (headingSchedule) headingSchedule.textContent = current.schedule;
      if (headingTime) headingTime.textContent = current.time;
      if (headingRoute) headingRoute.textContent = current.route;
      if (headingTraveler) headingTraveler.textContent = current.traveler;
      if (headingStatus) headingStatus.textContent = translate("fulfillmentPage.tableStatus");
      if (headingAction) headingAction.textContent = translate("fulfillmentPage.tableAction");
      setText('[data-fulfillment-focus-value="primary"]', current.primary);
      setText('[data-fulfillment-focus-value="fields"]', current.fields);
      setText('[data-fulfillment-focus-value="ops"]', current.ops);
      if (tabs.length) {
        addClasses(tabs[0].parentElement, "stitch-ui-segmented");
      }
      tabs.forEach((tab) => {
        const active = tab.getAttribute("data-fulfillment-mode") === currentMode;
        tab.className = active
          ? "stitch-ui-segment is-active rounded-full bg-primary px-5 py-2 text-sm font-semibold text-white shadow-sm"
          : "stitch-ui-segment rounded-full border border-outline-variant/20 bg-surface-container-low px-5 py-2 text-sm font-semibold text-on-surface transition-colors hover:bg-surface-container-high";
      });
    }

    function renderKpis(nextOrders) {
      const fastTrackCount = nextOrders.filter((item) => getFulfillmentCategory(item) === "fast_track").length;
      const visaCount = nextOrders.filter((item) => getFulfillmentCategory(item) === "visa").length;
      const pendingCount = nextOrders.filter((item) => {
        const status = String(getFulfillmentStatusValue(item)).toLowerCase();
        return !status.includes("confirm") && !status.includes("complete") && !status.includes("issued");
      }).length;
      const kpiValues = { all: nextOrders.length, fastTrack: fastTrackCount, visa: visaCount, pending: pendingCount };
      Object.entries(kpiValues).forEach(([key, value]) => {
        const node = qs(`[data-fulfillment-kpi-value="${key}"]`);
        if (node) node.textContent = String(value);
      });
    }

    function buildPlatformOptions(nextOrders) {
      if (!platformSelect) return;
      const currentValue = platformSelect.value;
      const options = Array.from(new Set(nextOrders.map((item) => item.source_platform).filter(Boolean))).sort();
      platformSelect.innerHTML = `
        <option value="">${translate("fulfillmentPage.allPlatforms")}</option>
        ${options.map((item) => `<option value="${escapeHtml(item)}">${escapeHtml(item)}</option>`).join("")}
      `;
      platformSelect.value = options.includes(currentValue) ? currentValue : "";
    }

    function buildStatusOptions(nextOrders) {
      if (!statusSelect) return;
      const currentValue = statusSelect.value;
      const options = Array.from(new Set(nextOrders.map((item) => getFulfillmentStatusValue(item)).filter(Boolean))).sort();
      statusSelect.innerHTML = `
        <option value="">${translate("fulfillmentPage.allStatuses")}</option>
        ${options.map((item) => `<option value="${escapeHtml(item)}">${escapeHtml(getStatusLabel(item))}</option>`).join("")}
      `;
      statusSelect.value = options.includes(currentValue) ? currentValue : "";
    }

    function normalizeFulfillmentFlightDate(value) {
      if (!value) return "";
      const raw = String(value).trim();
      if (/^\d{4}-\d{2}-\d{2}/.test(raw)) {
        return raw.slice(0, 10);
      }
      const date = new Date(raw);
      if (Number.isNaN(date.getTime())) return "";
      const parts = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Shanghai",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
      }).formatToParts(date);
      const map = Object.fromEntries(parts.map((part) => [part.type, part.value]));
      return `${map.year}-${map.month}-${map.day}`;
    }

    function getFulfillmentFlightDates(order) {
      return [
        order.arrival_date,
        order.departure_date,
        order.travel_date,
        ...(order.flights || []).map((flight) => flight.flight_date),
      ].map(normalizeFulfillmentFlightDate).filter(Boolean);
    }

    function isWithinFulfillmentFlightDateRange(order, startValue, endValue) {
      if (!startValue && !endValue) return true;
      const flightDates = getFulfillmentFlightDates(order);
      if (!flightDates.length) return false;
      const startDate = startValue && endValue && startValue > endValue ? endValue : startValue;
      const endDate = startValue && endValue && startValue > endValue ? startValue : endValue;
      return flightDates.some((targetDate) => {
        if (startDate && targetDate < startDate) return false;
        if (endDate && targetDate > endDate) return false;
        return true;
      });
    }

    function renderPagination(total) {
      if (!paginationContainer) return;
      addClasses(paginationContainer, "stitch-ui-pagination");
      const pageCount = Math.max(1, Math.ceil(total / pageSize));
      if (currentPage > pageCount) currentPage = pageCount;
      const startIndex = total === 0 ? 0 : (currentPage - 1) * pageSize;
      const endIndex = Math.min(startIndex + pageSize, total);
      const shownRange = total === 0 ? "0-0" : `${startIndex + 1}-${endIndex}`;
      const buttons = Array.from({ length: pageCount }, (_, index) => index + 1)
        .map((page) => `
          <button type="button" data-fulfillment-page="${page}" class="stitch-ui-pagination-item ${page === currentPage ? "is-active" : ""}">
            ${page}
          </button>
        `)
        .join("");

      paginationContainer.innerHTML = `
        <p class="stitch-ui-pagination-summary">${translate("fulfillmentPage.showing", { range: shownRange, total })}</p>
        <div class="stitch-ui-pagination-meta">
          <span class="stitch-ui-pagination-summary">${translate("fulfillmentPage.pageSummary", { current: currentPage, total: pageCount })}</span>
          <div class="stitch-ui-pagination-pages">
            <button type="button" data-fulfillment-prev class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentPage <= 1 ? "is-disabled" : ""}" ${currentPage <= 1 ? "disabled" : ""}>
              <span class="material-symbols-outlined text-sm">chevron_left</span>
            </button>
            ${buttons}
            <button type="button" data-fulfillment-next class="stitch-ui-pagination-item stitch-ui-pagination-arrow ${currentPage >= pageCount ? "is-disabled" : ""}" ${currentPage >= pageCount ? "disabled" : ""}>
              <span class="material-symbols-outlined text-sm">chevron_right</span>
            </button>
          </div>
        </div>
      `;

      const prevButton = qs("[data-fulfillment-prev]", paginationContainer);
      if (prevButton) prevButton.onclick = () => { if (currentPage > 1) { currentPage -= 1; renderRows(filteredOrders); } };
      const nextButton = qs("[data-fulfillment-next]", paginationContainer);
      if (nextButton) nextButton.onclick = () => { if (currentPage < pageCount) { currentPage += 1; renderRows(filteredOrders); } };
      qsa("[data-fulfillment-page]", paginationContainer).forEach((button) => {
        button.onclick = () => {
          const nextPage = Number(button.getAttribute("data-fulfillment-page"));
          if (!Number.isNaN(nextPage)) {
            currentPage = nextPage;
            renderRows(filteredOrders);
          }
        };
      });
      applyEnterpriseComponentSkin(paginationContainer);
    }

    function renderRow(order, index) {
      const traveler = getFulfillmentTraveler(order);
      const route = parseRouteHints(order);
      const fastSchedule = getFastTrackSchedule(order);
      const visaSchedule = getVisaSchedule(order);
      const travelerCount = translate("fulfillmentPage.travelerCountLabel", { count: getTravelerCount(order) });
      const category = getFulfillmentCategory(order);
      const rowTone = index % 2 === 1 ? "bg-surface-container-low/40" : "";

      let servicePrimary = getFulfillmentServiceLabel(order);
      let serviceSecondary = order.package_name || order.product_name || "-";
      let schedulePrimary = fastSchedule.primary;
      let scheduleSecondary = fastSchedule.secondary;
      let timePrimary = order.departure_time || translate("fulfillmentPage.timePending");
      let timeSecondary = order.arrival_time || "-";
      let routePrimary = `${route.direction} / ${route.airport}`;
      let routeSecondary = order.flight_number || order.flights?.[0]?.flight_number || "-";
      let travelerPrimary = traveler.traveler;
      let travelerSecondary = traveler.contact;

      if (currentMode === "visa") {
        servicePrimary = order.visa_option || servicePrimary;
        serviceSecondary = order.product_name || "-";
        schedulePrimary = visaSchedule.primary;
        scheduleSecondary = visaSchedule.secondary;
        timePrimary =
          order.visa_issuance_date
            ? formatTravelDate(order.visa_issuance_date)
            : translate("fulfillmentPage.timePending");
        timeSecondary =
          order.booked_at
            ? formatBookedAt(order.booked_at)
            : "-";
        routePrimary = traveler.traveler || translate("fulfillmentPage.visaApplicantFallback");
        routeSecondary = traveler.nationality || "-";
        travelerPrimary = traveler.contact;
        travelerSecondary = travelerCount;
      } else if (currentMode === "all" && category === "visa") {
        routeSecondary = traveler.nationality || "-";
        timePrimary =
          order.visa_issuance_date
            ? formatTravelDate(order.visa_issuance_date)
            : translate("fulfillmentPage.timePending");
        timeSecondary =
          order.booked_at
            ? formatBookedAt(order.booked_at)
            : "-";
      } else if (currentMode === "all") {
        routeSecondary = order.flight_number || order.flights?.[0]?.flight_number || travelerCount;
        timeSecondary = order.arrival_time || "-";
      }

      return `
        <tr class="${rowTone} transition-colors hover:bg-surface-container-low" data-fulfillment-index="${index}">
          <td class="px-4 py-4 align-top">
            <p class="font-semibold text-primary">${escapeHtml(order.platform_order_id || "-")}</p>
            <p class="mt-1 text-xs text-slate-500">${escapeHtml(order.source_platform || "-")}</p>
          </td>
          <td class="px-4 py-4 align-top">
            <p class="font-semibold text-on-surface">${escapeHtml(servicePrimary)}</p>
            <p class="mt-1 text-xs text-slate-500">${escapeHtml(serviceSecondary)}</p>
          </td>
          <td class="px-4 py-4 align-top">
            <p class="font-medium text-on-surface">${escapeHtml(schedulePrimary)}</p>
            <p class="mt-1 text-xs text-slate-500">${escapeHtml(scheduleSecondary)}</p>
          </td>
          <td class="px-4 py-4 align-top">
            <p class="font-medium text-on-surface">${escapeHtml(timePrimary)}</p>
            <p class="mt-1 text-xs text-slate-500">${escapeHtml(timeSecondary)}</p>
          </td>
          <td class="px-4 py-4 align-top">
            <p class="font-medium text-on-surface">${escapeHtml(routePrimary)}</p>
            <p class="mt-1 text-xs text-slate-500">${escapeHtml(routeSecondary)}</p>
          </td>
          <td class="px-4 py-4 align-top">
            <p class="font-medium text-on-surface">${escapeHtml(travelerPrimary)}</p>
            <p class="mt-1 text-xs text-slate-500">${escapeHtml(travelerSecondary)}</p>
          </td>
          <td class="px-4 py-4 align-top">${createStatusPill(getFulfillmentStatusValue(order))}</td>
          <td class="px-4 py-4 text-right align-top">
            <button type="button" class="rounded-md border border-outline-variant/20 px-3 py-1.5 text-xs font-semibold text-primary transition-colors hover:bg-surface-container-low" data-fulfillment-view="${index}">
              ${translate("fulfillmentPage.actionView")}
            </button>
          </td>
        </tr>
      `;
    }

    function renderRows(nextOrders) {
      if (!tbody) return;
      const startIndex = nextOrders.length === 0 ? 0 : (currentPage - 1) * pageSize;
      const endIndex = Math.min(startIndex + pageSize, nextOrders.length);
      visibleOrders = nextOrders.slice(startIndex, endIndex);

      if (visibleOrders.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan="7" class="px-4 py-12 text-center text-sm text-on-surface-variant">
              ${translate("fulfillmentPage.empty")}
            </td>
          </tr>
        `;
        renderPagination(nextOrders.length);
        return;
      }

      tbody.innerHTML = visibleOrders.map((order, index) => renderRow(order, index)).join("");
      renderPagination(nextOrders.length);
    }

    function applyFilters() {
      const keyword = (keywordInput?.value || "").trim().toLowerCase();
      const flightDateFrom = flightDateFromInput?.value || "";
      const flightDateTo = flightDateToInput?.value || "";
      const platform = platformSelect?.value || "";
      const serviceType = typeSelect?.value || "";
      const status = statusSelect?.value || "";

      filteredOrders = orders.filter((order) => {
        const category = getFulfillmentCategory(order);
        if (currentMode !== "all" && category !== currentMode) return false;
        if (!isWithinFulfillmentFlightDateRange(order, flightDateFrom, flightDateTo)) return false;
        if (platform && order.source_platform !== platform) return false;
        if (serviceType && category !== serviceType) return false;
        if (status && getFulfillmentStatusValue(order) !== status) return false;
        if (keyword && !buildFulfillmentSearchIndex(order).includes(keyword)) return false;
        return true;
      });

      currentPage = 1;
      applyModeCards();
      renderKpis(filteredOrders);
      renderRows(filteredOrders);
    }

    function getFulfillmentExportServiceType() {
      return currentMode === "fast_track" || currentMode === "visa" ? currentMode : "all";
    }

    function buildFulfillmentExportParams() {
      const params = new URLSearchParams();
      const serviceType = getFulfillmentExportServiceType();
      const keyword = (keywordInput?.value || "").trim();
      const platform = platformSelect?.value || "";
      const status = statusSelect?.value || "";
      const dateFrom = flightDateFromInput?.value || "";
      const dateTo = flightDateToInput?.value || "";

      params.set("scope", serviceType);
      if (keyword) params.set("keyword", keyword);
      if (platform) params.set("source_platform", platform);
      if (status) params.set("fulfillment_status", status);
      if (dateFrom) params.set("fulfillment_date_from", dateFrom);
      if (dateTo) params.set("fulfillment_date_to", dateTo);
      return params;
    }

    async function exportFulfillmentOrders() {
      const token = getAuthToken();
      const params = buildFulfillmentExportParams();
      const response = await fetch(`${API_BASE}/orders/fulfillment-export?${params.toString()}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        alert(formatRequestError(createRequestError(data.detail, response.status, data.request_id), translate("common.requestFailed")));
        return;
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      const serviceType = getFulfillmentExportServiceType();
      const dateStamp = new Date().toISOString().slice(0, 10);
      anchor.href = url;
      anchor.download = `${translate("fulfillmentPage.exportFileName")}-${serviceType}-${dateStamp}.xlsx`;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(url);
    }

    async function loadFulfillmentOrders() {
      const allOrders = await getOrdersSnapshot(500);
      orders = allOrders
        .filter((order) => isFulfillmentCandidate(order))
        .sort((a, b) => new Date(b.updated_at || b.booked_at || 0) - new Date(a.updated_at || a.booked_at || 0));
      buildPlatformOptions(orders);
      buildStatusOptions(orders);
      applyFilters();
    }

    if (keywordInput) keywordInput.oninput = () => applyFilters();
    if (flightDateFromInput) flightDateFromInput.onchange = () => applyFilters();
    if (flightDateToInput) flightDateToInput.onchange = () => applyFilters();
    if (platformSelect) platformSelect.onchange = () => applyFilters();
    if (typeSelect) typeSelect.onchange = () => applyFilters();
    if (statusSelect) statusSelect.onchange = () => applyFilters();
    tabs.forEach((tab) => {
      tab.onclick = () => {
        currentMode = tab.getAttribute("data-fulfillment-mode") || "all";
        applyFilters();
      };
    });
    if (resetButton) {
      resetButton.onclick = () => {
        if (keywordInput) keywordInput.value = "";
        if (flightDateFromInput) flightDateFromInput.value = "";
        if (flightDateToInput) flightDateToInput.value = "";
        if (platformSelect) platformSelect.value = "";
        if (typeSelect) typeSelect.value = "";
        if (statusSelect) statusSelect.value = "";
        currentMode = "all";
        applyFilters();
      };
    }
    if (refreshButton) refreshButton.onclick = async () => { await loadFulfillmentOrders(); };
    if (exportButton) exportButton.onclick = async () => { await exportFulfillmentOrders(); };
    if (tbody) {
      tbody.onclick = (event) => {
        const actionButton = event.target.closest("[data-fulfillment-view]");
        const row = event.target.closest("[data-fulfillment-index]");
        const target = actionButton || row;
        if (!target) return;
        const index = Number(target.getAttribute(actionButton ? "data-fulfillment-view" : "data-fulfillment-index"));
        const order = visibleOrders[index];
        if (order) openOrderDetailModal(order);
      };
    }

    applyModeCards();
    await loadFulfillmentOrders();
  }

async function hydrateOrderStats() {
    const bookedDateFromInput = qs("#order-booked-date-from");
    const bookedDateToInput = qs("#order-booked-date-to");
    const travelDateFromInput = qs("#order-travel-date-from");
    const travelDateToInput = qs("#order-travel-date-to");
    const changeTypeSelect = qs("#order-change-type-filter");
    const changePlatformSelect = qs("#order-change-platform-filter");
    const resetFiltersButton = qs("[data-order-change-reset]");
    const trendChartElement = qs("#order-trend-chart");
    const exportButton = qs("[data-stats-export]");
    let lastStatsRequestId = 0;
    let orderTrendChart = null;

    if (exportButton) {
      exportButton.classList.toggle("hidden", !hasPermission("orders.export"));
    }

    function setStatsText(ref, value) {
      setText(ref, value);
    }

    function getOrderChangeTypeLabel(changeType) {
      const changeTypeMap = {
        created: currentLanguage === "en" ? "Created" : (currentLanguage === "zh-Hant" ? "新增" : "新增"),
        updated: currentLanguage === "en" ? "Updated" : (currentLanguage === "zh-Hant" ? "修改" : "修改"),
        cancelled: currentLanguage === "en" ? "Cancelled" : (currentLanguage === "zh-Hant" ? "取消" : "取消"),
        rescheduled: currentLanguage === "en" ? "Rescheduled" : (currentLanguage === "zh-Hant" ? "改期" : "改期"),
      };
      return changeTypeMap[changeType] || changeType;
    }

    function formatDateInputValue(value) {
      const year = value.getFullYear();
      const month = String(value.getMonth() + 1).padStart(2, "0");
      const day = String(value.getDate()).padStart(2, "0");
      return `${year}-${month}-${day}`;
    }

    function getDefaultOrderStatsBookedRange() {
      const endDate = new Date();
      const startDate = new Date(endDate);
      startDate.setDate(endDate.getDate() - 29);
      return {
        from: formatDateInputValue(startDate),
        to: formatDateInputValue(endDate),
      };
    }

    function resetOrderStatsDateRange() {
      const defaultBookedRange = getDefaultOrderStatsBookedRange();
      if (bookedDateFromInput) bookedDateFromInput.value = defaultBookedRange.from;
      if (bookedDateToInput) bookedDateToInput.value = defaultBookedRange.to;
      if (travelDateFromInput) travelDateFromInput.value = "";
      if (travelDateToInput) travelDateToInput.value = "";
    }

    function renderTrend(series) {
      if (!trendChartElement || !window.echarts) {
        return;
      }

      if (!orderTrendChart) {
        orderTrendChart = window.echarts.init(trendChartElement);
      }

      const labels = series.map((item) => {
        if (!item?.date) {
          return "--";
        }
        return new Intl.DateTimeFormat(getCurrentLocale(), {
          month: isChineseLanguage() ? "numeric" : "short",
          day: "2-digit",
        }).format(new Date(item.date));
      });

      const tooltipDateFormatter = new Intl.DateTimeFormat(getCurrentLocale(), {
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
      });

      orderTrendChart.setOption(
        {
          animationDuration: 500,
          animationEasing: "cubicOut",
          color: ["#00346f", "#48626e", "#ba1a1a"],
          grid: {
            left: 28,
            right: 24,
            top: 56,
            bottom: 28,
            containLabel: true,
          },
          legend: {
            top: 0,
            right: 0,
            itemWidth: 10,
            itemHeight: 10,
            textStyle: {
              color: "#64748b",
              fontSize: 11,
              fontWeight: 700,
            },
            data: [
              translate("statsPage.orderLegendTotal"),
              translate("statsPage.orderLegendConfirmed"),
              translate("statsPage.orderLegendCancelled"),
            ],
          },
          tooltip: {
            trigger: "axis",
            backgroundColor: "rgba(15, 23, 42, 0.92)",
            borderWidth: 0,
            padding: [10, 12],
            textStyle: {
              color: "#f8fafc",
              fontSize: 12,
            },
            axisPointer: {
              type: "line",
              lineStyle: {
                color: "rgba(0, 74, 153, 0.28)",
                width: 1,
              },
            },
            formatter(params) {
              const first = params?.[0];
              const rawDate = first?.data?.rawDate;
              const title = rawDate ? tooltipDateFormatter.format(new Date(rawDate)) : first?.axisValueLabel || "--";
              const lines = params.map((item) => {
                const marker = `<span style="display:inline-block;margin-right:8px;width:8px;height:8px;border-radius:9999px;background:${item.color};"></span>`;
                return `${marker}${item.seriesName}: ${item.data?.value ?? 0}`;
              });
              return [title, ...lines].join("<br/>");
            },
          },
          xAxis: {
            type: "category",
            boundaryGap: false,
            data: labels,
            axisLine: {
              lineStyle: {
                color: "rgba(148, 163, 184, 0.3)",
              },
            },
            axisTick: { show: false },
            axisLabel: {
              color: "#94a3b8",
              fontSize: 11,
              margin: 14,
            },
          },
          yAxis: {
            type: "value",
            minInterval: 1,
            splitNumber: 4,
            axisLabel: {
              color: "#94a3b8",
              fontSize: 11,
            },
            axisLine: { show: false },
            axisTick: { show: false },
            splitLine: {
              lineStyle: {
                color: "rgba(148, 163, 184, 0.14)",
                type: "dashed",
              },
            },
          },
          series: [
            {
              name: translate("statsPage.orderLegendTotal"),
              type: "line",
              smooth: 0.35,
              symbol: "circle",
              symbolSize: 7,
              lineStyle: { width: 4 },
              itemStyle: {
                borderColor: "#ffffff",
                borderWidth: 2,
              },
              areaStyle: {
                color: new window.echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: "rgba(0, 52, 111, 0.22)" },
                  { offset: 1, color: "rgba(0, 52, 111, 0.02)" },
                ]),
              },
              emphasis: { focus: "series" },
              data: series.map((item) => ({
                value: item.total_orders || 0,
                rawDate: item.date,
              })),
            },
            {
              name: translate("statsPage.orderLegendConfirmed"),
              type: "line",
              smooth: 0.35,
              symbol: "circle",
              symbolSize: 6,
              lineStyle: { width: 3 },
              itemStyle: {
                borderColor: "#ffffff",
                borderWidth: 2,
              },
              emphasis: { focus: "series" },
              data: series.map((item) => ({
                value: item.confirmed_orders || 0,
                rawDate: item.date,
              })),
            },
            {
              name: translate("statsPage.orderLegendCancelled"),
              type: "line",
              smooth: 0.25,
              symbol: "circle",
              symbolSize: 6,
              lineStyle: { width: 3 },
              itemStyle: {
                borderColor: "#ffffff",
                borderWidth: 2,
              },
              emphasis: { focus: "series" },
              data: series.map((item) => ({
                value: item.cancelled_orders || 0,
                rawDate: item.date,
              })),
            },
          ],
        },
        true,
      );
    }

    function renderKpis(kpis) {
      const labelMap = {
        total_orders: translate("statsPage.totalOrders"),
        confirmed_orders: translate("statsPage.confirmedOrders"),
        cancelled_orders: translate("statsPage.cancelledOrders"),
        pending_orders: translate("statsPage.pendingOrders"),
        changed_orders: translate("statsPage.changedOrders"),
        unique_products: translate("statsPage.uniqueProducts"),
      };
      kpis.forEach((item) => {
        setStatsText(`[data-kpi-label="${item.label}"]`, labelMap[item.label] || item.label);
        setStatsText(`[data-kpi-value="${item.label}"]`, String(item.value));
        setStatsText(`[data-kpi-note="${item.label}"]`, item.note);
      });
    }

    function renderOrderChanges(items) {
      const body = qs("[data-order-change-body]");
      if (!body) return;
      const changeTypeColorMap = {
        created: "stitch-ui-tag stitch-ui-tag-processing",
        updated: "stitch-ui-tag stitch-ui-tag-neutral",
        cancelled: "stitch-ui-tag stitch-ui-tag-error",
        rescheduled: "stitch-ui-tag stitch-ui-tag-warning",
      };
      body.innerHTML = items.length
        ? items.map((item) => `
            <tr class="border-b border-outline-variant/5 transition-colors hover:bg-surface-container-low">
              <td class="w-[160px] min-w-[160px] px-4 py-4 text-xs text-slate-500 align-top">${escapeHtml(formatDateTime(item.created_at))}</td>
              <td class="w-[120px] min-w-[120px] px-4 py-4 align-top"><span class="${changeTypeColorMap[item.change_type] || "stitch-ui-tag stitch-ui-tag-neutral"}">${escapeHtml(getOrderChangeTypeLabel(item.change_type))}</span></td>
              <td class="w-[180px] min-w-[180px] px-4 py-4 font-semibold text-primary align-top">${escapeHtml(item.platform_order_id)}</td>
              <td class="w-[120px] min-w-[120px] px-4 py-4 align-top">${escapeHtml(item.source_platform)}</td>
              <td class="px-4 py-4 text-sm text-on-surface-variant whitespace-pre-line break-words">${escapeHtml(item.change_summary || "-")}</td>
            </tr>
          `).join("")
        : `<tr><td colspan="5" class="px-4 py-8 text-center text-sm text-on-surface-variant">${translate("statsPage.noRecentChanges")}</td></tr>`;
    }

    function applyStatsTranslations(accounts) {
      setPlaceholder('header input[type="text"]', translate("statsPage.searchPlaceholder"));
      setStatsText("[data-stats-title]", translate("statsPage.title"));
      setStatsText("[data-stats-subtitle]", translate("statsPage.subtitle"));
      setStatsText("[data-stats-export-label]", translate("statsPage.exportReport"));
      setStatsText("[data-stats-filter-range-label]", translate("statsPage.filterRange"));
      setStatsText("[data-stats-filter-platform-label]", translate("statsPage.filterPlatform"));
      setStatsText("[data-stats-filter-account-label]", translate("statsPage.filterAccount"));
      setStatsText("[data-order-changes-title]", translate("statsPage.orderChangesTitle"));
      setStatsText("[data-order-changes-subtitle]", translate("statsPage.orderChangesSubtitle"));
      setStatsText("[data-order-booked-range-label]", translate("statsPage.bookedDateRange"));
      setStatsText("[data-order-travel-range-label]", translate("statsPage.travelDateRange"));
      setStatsText("[data-order-change-type-label]", translate("statsPage.orderChangeType"));
      setStatsText("[data-order-change-platform-label]", translate("statsPage.orderChangePlatform"));
      setStatsText("[data-order-change-reset]", translate("statsPage.resetFilters"));
      setStatsText("[data-order-trend-title]", translate("statsPage.orderTrendTitle"));
      setStatsText("[data-order-trend-subtitle]", translate("statsPage.orderTrendSubtitle"));
      const changeHeaders = [
        translate("statsPage.tableTime"),
        translate("statsPage.tableType"),
        translate("statsPage.tableOrderId"),
        translate("statsPage.tablePlatform"),
        translate("statsPage.tableChangeSummary"),
      ];
      qsa("[data-order-change-headings] th").forEach((header, index) => {
        if (changeHeaders[index]) header.textContent = changeHeaders[index];
      });

      if (changePlatformSelect) {
        const previousValue = changePlatformSelect.value;
        changePlatformSelect.innerHTML = [
          `<option value="">${translate("statsPage.allPlatforms")}</option>`,
          ...Array.from(new Set(accounts.map((item) => item.source_platform))).map((platform) => `<option value="${platform}">${platform}</option>`),
        ].join("");
        changePlatformSelect.value = previousValue;
      }

      if (changeTypeSelect) {
        const previousValue = changeTypeSelect.value;
        changeTypeSelect.innerHTML = [
          `<option value="">${translate("statsPage.allChangeTypes")}</option>`,
          `<option value="created">${getOrderChangeTypeLabel("created")}</option>`,
          `<option value="updated">${getOrderChangeTypeLabel("updated")}</option>`,
          `<option value="cancelled">${getOrderChangeTypeLabel("cancelled")}</option>`,
          `<option value="rescheduled">${getOrderChangeTypeLabel("rescheduled")}</option>`,
        ].join("");
        changeTypeSelect.value = previousValue;
      }
    }

    function buildOrderStatsParams({ includeDays = true } = {}) {
      const params = new URLSearchParams();
      if (includeDays) params.set("days", "30");
      if (changeTypeSelect?.value) params.set("change_type", changeTypeSelect.value);
      if (changePlatformSelect?.value) {
        params.set(includeDays ? "change_source_platform" : "source_platform", changePlatformSelect.value);
      }
      if (bookedDateFromInput?.value) params.set("booked_date_from", bookedDateFromInput.value);
      if (bookedDateToInput?.value) params.set("booked_date_to", bookedDateToInput.value);
      if (travelDateFromInput?.value) params.set("travel_date_from", travelDateFromInput.value);
      if (travelDateToInput?.value) params.set("travel_date_to", travelDateToInput.value);
      return params;
    }

    async function loadStats() {
      const params = buildOrderStatsParams();

      const requestId = ++lastStatsRequestId;
      const [overview, accounts] = await Promise.all([
        api(`/order-stats/overview?${params.toString()}`),
        api("/platform-accounts"),
      ]);
      if (requestId !== lastStatsRequestId) {
        return;
      }

      applyStatsTranslations(accounts);
      renderKpis(overview.kpis);
      renderTrend(overview.order_trend);
      renderOrderChanges(overview.recent_order_changes);
    }

    async function exportOrderStatsOrders() {
      const params = buildOrderStatsParams({ includeDays: false });
      params.set("export_format", "xlsx");
      const token = getAuthToken();
      const response = await fetch(`${API_BASE}/orders/export?${params.toString()}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        alert(formatRequestError(createRequestError(data.detail, response.status, data.request_id), translate("common.requestFailed")));
        return;
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      const dateStamp = new Date().toISOString().slice(0, 10);
      anchor.href = url;
      anchor.download = `order-stats-orders-${dateStamp}.xlsx`;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(url);
    }

    if (bookedDateFromInput && !bookedDateFromInput.dataset.bound) {
      bookedDateFromInput.dataset.bound = "true";
      bookedDateFromInput.addEventListener("change", () => { loadStats().catch(console.error); });
    }
    if (bookedDateToInput && !bookedDateToInput.dataset.bound) {
      bookedDateToInput.dataset.bound = "true";
      bookedDateToInput.addEventListener("change", () => { loadStats().catch(console.error); });
    }
    if (travelDateFromInput && !travelDateFromInput.dataset.bound) {
      travelDateFromInput.dataset.bound = "true";
      travelDateFromInput.addEventListener("change", () => { loadStats().catch(console.error); });
    }
    if (travelDateToInput && !travelDateToInput.dataset.bound) {
      travelDateToInput.dataset.bound = "true";
      travelDateToInput.addEventListener("change", () => { loadStats().catch(console.error); });
    }
    if (changeTypeSelect && !changeTypeSelect.dataset.bound) {
      changeTypeSelect.dataset.bound = "true";
      changeTypeSelect.addEventListener("change", () => { loadStats().catch(console.error); });
    }
    if (changePlatformSelect && !changePlatformSelect.dataset.bound) {
      changePlatformSelect.dataset.bound = "true";
      changePlatformSelect.addEventListener("change", () => { loadStats().catch(console.error); });
    }
    if (resetFiltersButton && !resetFiltersButton.dataset.bound) {
      resetFiltersButton.dataset.bound = "true";
      resetFiltersButton.addEventListener("click", () => {
        resetOrderStatsDateRange();
        if (changeTypeSelect) changeTypeSelect.value = "";
        if (changePlatformSelect) changePlatformSelect.value = "";
        loadStats().catch(console.error);
      });
    }
    if (trendChartElement && !trendChartElement.dataset.bound) {
      trendChartElement.dataset.bound = "true";
      window.addEventListener("resize", () => {
        if (orderTrendChart) {
          orderTrendChart.resize();
        }
      });
    }
    if (exportButton && !exportButton.dataset.bound) {
      exportButton.dataset.bound = "true";
      exportButton.addEventListener("click", () => { exportOrderStatsOrders().catch(console.error); });
    }

    resetOrderStatsDateRange();
    await loadStats();
  }

  function applySettingsStaticTranslations() {
    document.title =
      currentLanguage === "en" ? "Executive Wayfarer | Settings" : `${translate("common.executiveWayfarer")} | ${translate("settingsPage.title")}`;
    setPlaceholder('header input[type="text"]', translate("settingsPage.searchPlaceholder"));
    setText("main h2", translate("settingsPage.title"));
    setText("main h2 + p", translate("settingsPage.subtitle"));

    const sideTitles = qsa("section h3");
    if (sideTitles[0]) sideTitles[0].textContent = translate("settingsPage.notifications");
    if (sideTitles[1]) sideTitles[1].textContent = translate("settingsPage.applicationPreferences");
    if (sideTitles[2]) sideTitles[2].textContent = translate("settingsPage.accountSecurity");
  }

  async function hydrateSettings() {
    applySettingsStaticTranslations();
    const canManagePlatformAccounts = hasPermission("platform_accounts.manage");
    const canManageAi = hasPermission("ai_preprocess.manage");
    const canManageUsers = hasPermission("users.manage");
    const ui = currentLanguage === "en"
      ? {
          username: "Username",
          role: "Role",
          assignedAccounts: "Assigned Accounts",
          accessManaged: "Managed by your administrator",
          adminConfigTitle: "Access & Configuration",
          adminConfigHint: "User access, platform configuration, and AI preprocessing are only available to administrators.",
          platformAccounts: "Platform Accounts",
          accountScopeHint: "Access scope follows assigned platform accounts for vendor users.",
          userAccessTitle: "User Access",
          userAccessHint: "Create users, assign roles, and control vendor data scope by platform account.",
          addUser: "Create User",
          editUser: "Edit",
          noUsers: "No users yet",
          noAccounts: "No platform accounts yet",
          userFormCreate: "Create User",
          userFormEdit: "Update User",
          userUsername: "Username",
          userFullName: "Full Name",
          userRole: "Role",
          userPassword: "Password",
          userPasswordEditHint: "Leave blank to keep the current password",
          userActive: "Active",
          userAssignments: "Assigned Platform Accounts",
          userAssignmentsHint: "Vendor users can only view orders from the selected platform accounts.",
          userSave: "Save User",
          userCancel: "Cancel",
          userStatusActive: "Active",
          userStatusInactive: "Inactive",
          roleAdmin: "Administrator",
          roleOperator: "Operator",
          roleVendor: "Vendor",
          scopeAll: "All platform accounts",
          scopeAssigned: "{count} assigned accounts",
          missingPassword: "Password must be at least 8 characters.",
          userCreateFailed: "Failed to save user.",
          userUpdateFailed: "Failed to update user.",
        }
      : {
          username: "登录账号",
          role: "角色",
          assignedAccounts: "授权账号",
          accessManaged: "由管理员统一维护",
          adminConfigTitle: "权限与配置",
          adminConfigHint: "用户权限、平台账号配置与 AI 预处理仅管理员可操作。",
          platformAccounts: "平台账号",
          accountScopeHint: "供应商用户的数据范围按所选平台账号控制。",
          userAccessTitle: "用户与权限",
          userAccessHint: "创建用户、分配角色，并按平台账号控制供应商的数据范围。",
          addUser: "新增用户",
          editUser: "编辑",
          noUsers: "暂无用户",
          noAccounts: "暂无平台账号",
          userFormCreate: "新增用户",
          userFormEdit: "更新用户",
          userUsername: "登录账号",
          userFullName: "姓名",
          userRole: "角色",
          userPassword: "密码",
          userPasswordEditHint: "留空表示不修改当前密码",
          userActive: "启用",
          userAssignments: "授权平台账号",
          userAssignmentsHint: "供应商用户只能查看所选平台账号下的订单数据。",
          userSave: "保存用户",
          userCancel: "取消",
          userStatusActive: "启用",
          userStatusInactive: "停用",
          roleAdmin: "管理员",
          roleOperator: "运营人员",
          roleVendor: "供应商",
          scopeAll: "全部平台账号",
          scopeAssigned: "已授权 {count} 个账号",
          missingPassword: "密码至少需要 8 位。",
          userCreateFailed: "保存用户失败。",
          userUpdateFailed: "更新用户失败。",
        };
    const roleOptions = [
      { value: "admin", label: ui.roleAdmin },
      { value: "operator", label: ui.roleOperator },
      { value: "vendor", label: ui.roleVendor },
    ];
    const [dashboard, accounts, aiPreprocessSettings, aiModelOptionsResponse, users] = await Promise.all([
      api("/dashboard"),
      canManagePlatformAccounts || canManageUsers ? api("/platform-accounts") : Promise.resolve([]),
      canManageAi ? api("/ai-preprocess-settings") : Promise.resolve(null),
      canManageAi ? api("/ai-model-options?include_disabled=true") : Promise.resolve([]),
      canManageUsers ? api("/users") : Promise.resolve([]),
    ]);
    const aiModelOptionsFromApi = Array.isArray(aiModelOptionsResponse) ? aiModelOptionsResponse : [];
    const profileCard = qsa("section")[0];

    if (profileCard && currentUser) {
      const labels = qsa("label", profileCard);
      if (labels[0]) labels[0].textContent = translate("settingsPage.fullName");
      if (labels[1]) labels[1].textContent = ui.username;
      if (labels[2]) labels[2].textContent = ui.role;
      if (labels[3]) labels[3].textContent = ui.assignedAccounts;

      const values = qsa("p.text-lg.font-semibold", profileCard);
      if (values[0]) values[0].textContent = currentUser.full_name || currentUser.username;
      if (values[1]) values[1].textContent = currentUser.username;
      if (values[2]) {
        values[2].textContent = getRoleLabel(currentUser.role);
      }
      if (values[3]) {
        values[3].textContent = currentUser.role === "vendor"
          ? ui.scopeAssigned.replace("{count}", String(currentUser.assigned_platform_account_ids?.length || 0))
          : ui.scopeAll;
      }

      const rolePill = qs(".bg-secondary-container", profileCard);
      if (rolePill) {
        rolePill.textContent = currentUser.is_active ? ui.userStatusActive : ui.userStatusInactive;
      }

      const actionButton = qs("button.px-6", profileCard);
      if (actionButton) {
        actionButton.textContent = ui.accessManaged;
        actionButton.disabled = true;
        actionButton.classList.add("cursor-not-allowed", "opacity-70");
      }
    }

    const notificationCard = qsa("section")[1];
    if (notificationCard) {
      const options = qsa(".flex.items-center.justify-between span.text-sm.font-medium", notificationCard);
      if (options[0]) options[0].textContent = translate("settingsPage.flightStatusUpdates");
      if (options[1]) options[1].textContent = translate("settingsPage.expenseApprovals");
      if (options[2]) options[2].textContent = translate("settingsPage.travelReminders");
      setText("p.text-xs", translate("settingsPage.notificationManaged"), notificationCard);
    }

    const appPrefs = qsa("section")[2];
    if (appPrefs) {
      const target =
        qs("#stitch-platform-account-manager", appPrefs)
        || qs(".grid.grid-cols-1.md\\:grid-cols-2.gap-10", appPrefs)
        || qs(".grid.grid-cols-1.gap-10", appPrefs);
      const editingAccountId = appPrefs.dataset.editingAccountId ? Number(appPrefs.dataset.editingAccountId) : null;
      const editingAccount = accounts.find((item) => item.id === editingAccountId) || null;
      const editingUserId = appPrefs.dataset.editingUserId ? Number(appPrefs.dataset.editingUserId) : null;
      const editingUser = users.find((item) => item.id === editingUserId) || null;
      if (target) {
        if (!canManagePlatformAccounts && !canManageUsers && !canManageAi) {
          target.outerHTML = `
            <div id="stitch-platform-account-manager" class="grid grid-cols-1 gap-4">
              <div class="rounded-xl bg-surface-container-high p-5 text-sm text-on-surface-variant">
                <p class="font-semibold text-on-surface">${ui.adminConfigTitle}</p>
                <p class="mt-2">${ui.adminConfigHint}</p>
              </div>
            </div>
          `;
        } else {
          const accountManagerHtml = canManagePlatformAccounts
            ? `
              <div class="space-y-4">
                <div>
                  <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.addPlatformAccount")}</label>
                  <p class="mt-2 text-[11px] text-on-surface-variant">${ui.accountScopeHint}</p>
                </div>
                <form id="platform-account-form" class="space-y-3">
                  <input type="hidden" name="account_id" value="${editingAccount?.id || ""}"/>
                  <input name="name" value="${escapeHtml(editingAccount?.name || "")}" placeholder="${translate("settingsPage.accountNamePlaceholder")}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                  <div class="grid grid-cols-2 gap-3">
                    <select name="source_platform" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20">
                      ${["KKday", "Klook", "Rezio"].map((platform) => `<option value="${platform}" ${editingAccount?.source_platform === platform ? "selected" : ""}>${platform}</option>`).join("")}
                    </select>
                    <input name="sync_interval_minutes" type="number" min="15" value="${editingAccount?.sync_interval_minutes || 240}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                  </div>
                  <input name="import_dir" value="${escapeHtml(editingAccount?.import_dir || "")}" placeholder="${translate("settingsPage.importDirPlaceholder")}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                  <div class="flex items-center gap-3">
                    <button class="px-6 py-2 bg-gradient-to-r from-primary to-primary-container text-on-primary rounded-md font-semibold text-sm hover:opacity-90 transition-opacity">${editingAccount ? translate("settingsPage.updatePlatformConfig") : translate("settingsPage.savePlatformConfig")}</button>
                    ${editingAccount ? `<button type="button" id="platform-account-cancel" class="px-6 py-2 rounded-md font-semibold text-sm border border-outline-variant/20 text-on-surface hover:bg-surface-container-low transition-colors">${translate("settingsPage.cancelEdit")}</button>` : ""}
                  </div>
                </form>
                <div class="space-y-2">
                  <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.connectedAccounts")}</label>
                  ${
                    accounts.length
                      ? accounts.map((item) => `
                        <div class="flex items-center justify-between gap-4 p-4 bg-surface-container-high rounded-lg">
                          <div class="min-w-0">
                            <p class="text-sm font-semibold">${item.source_platform} / ${item.name}</p>
                            <p class="text-[11px] text-on-surface-variant truncate">${item.import_dir}</p>
                          </div>
                          <div class="flex items-center gap-3 shrink-0">
                            <span class="text-[11px] font-bold text-primary">${translate("settingsPage.syncIntervalMinutes", { value: item.sync_interval_minutes })}</span>
                            <button type="button" data-account-edit="${item.id}" class="rounded-md border border-outline-variant/20 px-3 py-1.5 text-xs font-semibold text-on-surface hover:bg-surface-container-low transition-colors">${translate("settingsPage.editAccount")}</button>
                            <button type="button" data-account-delete="${item.id}" class="rounded-md border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-50 transition-colors">${translate("settingsPage.deleteAccount")}</button>
                          </div>
                        </div>
                      `).join("")
                      : `<div class="p-4 bg-surface-container-high rounded-lg text-sm text-on-surface-variant">${translate("settingsPage.noConnectedAccounts")}</div>`
                  }
                </div>
              </div>
            `
            : "";
          const userAccessHtml = canManageUsers
            ? `
              <div class="space-y-4">
                <div>
                  <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${ui.userAccessTitle}</label>
                  <p class="mt-2 text-[11px] text-on-surface-variant">${ui.userAccessHint}</p>
                </div>
                <form id="user-access-form" class="space-y-3">
                  <input type="hidden" name="user_id" value="${editingUser?.id || ""}"/>
                  <div class="grid grid-cols-2 gap-3">
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${ui.userUsername}</label>
                      <input name="username" value="${escapeHtml(editingUser?.username || "")}" ${editingUser ? "disabled" : ""} class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                    </div>
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${ui.userFullName}</label>
                      <input name="full_name" value="${escapeHtml(editingUser?.full_name || "")}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                    </div>
                  </div>
                  <div class="grid grid-cols-2 gap-3">
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${ui.userRole}</label>
                      <select name="role" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20">
                        ${roleOptions.map((option) => `<option value="${option.value}" ${editingUser?.role === option.value ? "selected" : ""}>${option.label}</option>`).join("")}
                      </select>
                    </div>
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${ui.userPassword}</label>
                      <input name="password" type="password" placeholder="${editingUser ? ui.userPasswordEditHint : ""}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                    </div>
                  </div>
                  <label class="flex items-center gap-3 rounded-lg bg-surface-container-high p-3 text-sm font-medium">
                    <input name="is_active" type="checkbox" class="rounded border-outline-variant text-primary focus:ring-primary/20" ${editingUser?.is_active ?? true ? "checked" : ""}/>
                    <span>${ui.userActive}</span>
                  </label>
                  <div class="space-y-2 rounded-lg bg-surface-container-high p-4">
                    <div class="flex items-center justify-between gap-4">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${ui.userAssignments}</label>
                      <span class="text-[11px] text-on-surface-variant">${ui.userAssignmentsHint}</span>
                    </div>
                    ${
                      accounts.length
                        ? `<div class="grid grid-cols-1 gap-2">${accounts.map((account) => `
                            <label class="flex items-center gap-3 rounded-lg bg-surface-container-lowest px-3 py-2 text-sm">
                              <input name="assigned_platform_account_ids" type="checkbox" value="${account.id}" class="rounded border-outline-variant text-primary focus:ring-primary/20" ${(editingUser?.assigned_platform_account_ids || []).includes(account.id) ? "checked" : ""}/>
                              <span>${account.source_platform} / ${account.name}</span>
                            </label>
                          `).join("")}</div>`
                        : `<div class="text-sm text-on-surface-variant">${ui.noAccounts}</div>`
                    }
                  </div>
                  <div class="flex items-center gap-3">
                    <button class="px-6 py-2 bg-gradient-to-r from-primary to-primary-container text-on-primary rounded-md font-semibold text-sm hover:opacity-90 transition-opacity">${editingUser ? ui.userFormEdit : ui.userFormCreate}</button>
                    ${editingUser ? `<button type="button" id="user-access-cancel" class="px-6 py-2 rounded-md font-semibold text-sm border border-outline-variant/20 text-on-surface hover:bg-surface-container-low transition-colors">${ui.userCancel}</button>` : ""}
                  </div>
                </form>
                <div class="space-y-2">
                  ${users.length
                    ? users.map((user) => `
                      <div class="flex items-center justify-between gap-4 rounded-lg bg-surface-container-high p-4">
                        <div class="min-w-0">
                          <p class="text-sm font-semibold">${escapeHtml(user.full_name)} <span class="text-xs font-normal text-on-surface-variant">(${escapeHtml(user.username)})</span></p>
                          <p class="text-[11px] text-on-surface-variant">${getRoleLabel(user.role)} · ${user.is_active ? ui.userStatusActive : ui.userStatusInactive} · ${user.role === "vendor" ? ui.scopeAssigned.replace("{count}", String((user.assigned_platform_account_ids || []).length)) : ui.scopeAll}</p>
                        </div>
                        <button type="button" data-user-edit="${user.id}" class="rounded-md border border-outline-variant/20 px-3 py-1.5 text-xs font-semibold text-on-surface hover:bg-surface-container-low transition-colors">${ui.editUser}</button>
                      </div>
                    `).join("")
                    : `<div class="rounded-lg bg-surface-container-high p-4 text-sm text-on-surface-variant">${ui.noUsers}</div>`}
                </div>
              </div>
            `
            : "";
          const noProviderLabel = currentLanguage === "en" ? "No model providers available" : "当前无可用模型提供商";
          const noModelLabel = currentLanguage === "en" ? "No available models" : "当前无可用模型";
          const aiModelRecords = aiModelOptionsFromApi
            .map((item) => ({
              provider: String(item.provider || "").trim().toLowerCase(),
              model: String(item.model_id || "").trim(),
              label: String(item.display_name || item.model_id || "").trim(),
              is_enabled: item.is_enabled !== false,
              sort_order: Number(item.sort_order ?? 100),
            }))
            .filter((item) => item.provider && item.model && item.is_enabled)
            .sort((left, right) => left.provider.localeCompare(right.provider) || left.sort_order - right.sort_order || left.label.localeCompare(right.label));
          const aiProviderConfigs = aiPreprocessSettings?.provider_configs && typeof aiPreprocessSettings.provider_configs === "object"
            ? aiPreprocessSettings.provider_configs
            : {};
          const getAiProviderConfig = (provider) => aiProviderConfigs[String(provider || "").trim().toLowerCase()] || null;
          const providerValues = [...new Set(aiModelRecords.map((item) => item.provider))];
          const selectedProvider = providerValues.includes(String(aiPreprocessSettings?.provider || "").trim().toLowerCase())
            ? String(aiPreprocessSettings.provider).trim().toLowerCase()
            : (providerValues[0] || "");
          const providerModels = aiModelRecords.filter((item) => item.provider === selectedProvider);
          const selectedProviderConfig = getAiProviderConfig(selectedProvider);
          const selectedModel = providerModels.some((item) => item.model === String(aiPreprocessSettings?.model || "").trim())
            ? String(aiPreprocessSettings.model).trim()
            : (providerModels[0]?.model || "");
          const providerSelectHtml = providerValues.length
            ? providerValues.map((provider) => `<option value="${escapeHtml(provider)}" ${provider === selectedProvider ? "selected" : ""}>${escapeHtml(provider)}</option>`).join("")
            : `<option value="" selected disabled>${noProviderLabel}</option>`;
          const modelSelectHtml = providerModels.length
            ? providerModels.map((item) => `<option value="${escapeHtml(item.model)}" ${item.model === selectedModel ? "selected" : ""}>${escapeHtml(item.label || item.model)}</option>`).join("")
            : `<option value="" selected disabled>${noModelLabel}</option>`;
          const aiSaveDisabled = selectedProvider && selectedModel ? "" : "disabled";
          const legacyAiOrderEnabled = Boolean(aiPreprocessSettings?.order_enabled ?? aiPreprocessSettings?.enabled);
          const legacyAiEmailEnabled = Boolean(aiPreprocessSettings?.email_enabled ?? aiPreprocessSettings?.enabled);
          const aiManagerHtml = canManageAi && aiPreprocessSettings
            ? `
              <div class="space-y-4">
                <div>
                  <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.aiPreprocessTitle")}</label>
                  <p class="mt-2 text-[11px] text-on-surface-variant">${translate("settingsPage.aiPreprocessDescription")}</p>
                </div>
                <form id="ai-preprocess-form" class="space-y-3">
                  <label class="flex items-center gap-3 rounded-lg bg-surface-container-high p-3 text-sm font-medium">
                    <input name="order_enabled" type="checkbox" class="rounded border-outline-variant text-primary focus:ring-primary/20" ${legacyAiOrderEnabled ? "checked" : ""}/>
                    <span>${translate("settingsPage.aiPreprocessEnabled")}</span>
                  </label>
                  <label class="flex items-center gap-3 rounded-lg bg-surface-container-high p-3 text-sm font-medium">
                    <input name="email_enabled" type="checkbox" class="rounded border-outline-variant text-primary focus:ring-primary/20" ${legacyAiEmailEnabled ? "checked" : ""}/>
                    <span>${translate("settingsPage.aiPreprocessEmailEnabled")}</span>
                  </label>
                  <div class="grid grid-cols-2 gap-3">
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.aiPreprocessProvider")}</label>
                      <select name="provider" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20">
                        ${providerSelectHtml}
                      </select>
                    </div>
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.aiPreprocessModel")}</label>
                      <select name="model" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20">
                        ${modelSelectHtml}
                      </select>
                    </div>
                  </div>
                  <div class="grid grid-cols-2 gap-3">
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.aiPreprocessApiKey")}</label>
                      <input name="api_key" type="password" value="${escapeHtml(selectedProviderConfig?.api_key ?? aiPreprocessSettings.api_key ?? "")}" placeholder="${translate("settingsPage.aiPreprocessApiKeyPlaceholder")}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                    </div>
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.aiPreprocessBaseUrl")}</label>
                      <input name="base_url" value="${escapeHtml(selectedProviderConfig?.base_url ?? aiPreprocessSettings.base_url ?? "")}" placeholder="${translate("settingsPage.aiPreprocessBaseUrlPlaceholder")}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                    </div>
                  </div>
                  <div class="grid grid-cols-2 gap-3">
                    <div class="space-y-1">
                      <label class="text-[10px] uppercase tracking-wider font-bold text-outline">${translate("settingsPage.aiPreprocessTimeout")}</label>
                      <input name="timeout_seconds" type="number" min="10" max="600" value="${selectedProviderConfig?.timeout_seconds || aiPreprocessSettings.timeout_seconds || 300}" class="w-full bg-surface-container-highest border-none rounded-md py-3 text-sm focus:ring-2 focus:ring-primary/20"/>
                    </div>
                  </div>
                  <button ${aiSaveDisabled} class="px-6 py-2 bg-gradient-to-r from-primary to-primary-container text-on-primary rounded-md font-semibold text-sm hover:opacity-90 transition-opacity disabled:cursor-not-allowed disabled:opacity-50">${translate("settingsPage.aiPreprocessSave")}</button>
                </form>
              </div>
            `
            : "";
          target.outerHTML = `
            <div id="stitch-platform-account-manager" class="grid grid-cols-1 gap-10">
              ${accountManagerHtml}
              ${userAccessHtml}
              ${aiManagerHtml}
            </div>
          `;
        }
      }

      const form = document.getElementById("platform-account-form");
      if (form && !form.dataset.bound) {
        form.dataset.bound = "true";
        form.addEventListener("submit", async (event) => {
          event.preventDefault();
          const formData = new FormData(form);
          const payload = Object.fromEntries(formData.entries());
          const accountId = payload.account_id ? Number(payload.account_id) : null;
          delete payload.account_id;
          payload.sync_interval_minutes = Number(payload.sync_interval_minutes);
          try {
            if (accountId) {
              await api(`/platform-accounts/${accountId}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
              });
            } else {
              await api("/platform-accounts", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
              });
            }
            delete appPrefs.dataset.editingAccountId;
            await hydrateSettings();
          } catch (error) {
            alert(formatRequestError(error, accountId ? translate("settingsPage.updatePlatformConfig") : translate("common.createFailed")));
          }
        });
      }

      const cancelButton = document.getElementById("platform-account-cancel");
      if (cancelButton && !cancelButton.dataset.bound) {
        cancelButton.dataset.bound = "true";
        cancelButton.addEventListener("click", async () => {
          delete appPrefs.dataset.editingAccountId;
          await hydrateSettings();
        });
      }

      const aiPreprocessForm = document.getElementById("ai-preprocess-form");
      if (aiPreprocessForm && !aiPreprocessForm.dataset.bound) {
        aiPreprocessForm.dataset.bound = "true";
        const providerSelect = qs('select[name="provider"]', aiPreprocessForm);
        const modelSelect = qs('select[name="model"]', aiPreprocessForm);
        if (providerSelect && modelSelect) {
          const renderModelOptionsForProvider = (provider) => {
            const nextModels = aiModelRecords.filter((item) => item.provider === provider);
            modelSelect.innerHTML = nextModels.length
              ? nextModels.map((item) => `<option value="${escapeHtml(item.model)}">${escapeHtml(item.label || item.model)}</option>`).join("")
              : `<option value="" selected disabled>${noModelLabel}</option>`;
          };
          const applyProviderConfig = (provider) => {
            const config = getAiProviderConfig(provider);
            const apiKeyInput = qs('input[name="api_key"]', aiPreprocessForm);
            const baseUrlInput = qs('input[name="base_url"]', aiPreprocessForm);
            const timeoutInput = qs('input[name="timeout_seconds"]', aiPreprocessForm);
            if (apiKeyInput) apiKeyInput.value = config?.api_key || "";
            if (baseUrlInput) baseUrlInput.value = config?.base_url || "";
            if (timeoutInput) timeoutInput.value = String(config?.timeout_seconds || 300);
          };
          providerSelect.addEventListener("change", () => {
            const provider = String(providerSelect.value || "").trim().toLowerCase();
            renderModelOptionsForProvider(provider);
            applyProviderConfig(provider);
          });
        }
        aiPreprocessForm.addEventListener("submit", async (event) => {
          event.preventDefault();
          const formData = new FormData(aiPreprocessForm);
          const provider = String(formData.get("provider") || "").trim();
          const model = String(formData.get("model") || "").trim();
          if (!provider || !model) {
            alert(currentLanguage === "en" ? "Add available AI models through the API before saving." : "请先通过 API 维护可用 AI 模型后再保存。");
            return;
          }
          const orderEnabled = qs('input[name="order_enabled"]', aiPreprocessForm)?.checked || false;
          const emailEnabled = qs('input[name="email_enabled"]', aiPreprocessForm)?.checked || false;
          const payload = {
            enabled: orderEnabled || emailEnabled,
            order_enabled: orderEnabled,
            email_enabled: emailEnabled,
            provider,
            model,
            api_key: String(formData.get("api_key") || "").trim() || null,
            base_url: String(formData.get("base_url") || "").trim() || null,
            timeout_seconds: Number(formData.get("timeout_seconds") || 300),
          };
          try {
            await api("/ai-preprocess-settings", {
              method: "PUT",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload),
            });
            await hydrateSettings();
          } catch (error) {
            alert(formatRequestError(error, translate("common.requestFailed")));
          }
        });
      }

      qsa("[data-account-edit]", appPrefs).forEach((button) => {
        if (button.dataset.bound) return;
        button.dataset.bound = "true";
        button.addEventListener("click", async () => {
          appPrefs.dataset.editingAccountId = button.getAttribute("data-account-edit");
          await hydrateSettings();
        });
      });

      qsa("[data-account-delete]", appPrefs).forEach((button) => {
        if (button.dataset.bound) return;
        button.dataset.bound = "true";
        button.addEventListener("click", async () => {
          const accountId = button.getAttribute("data-account-delete");
          if (!accountId) return;
          const confirmed = window.confirm(currentLanguage === "en" ? "Delete this platform account?" : "确认删除这个平台账号吗？");
          if (!confirmed) return;
          try {
            await api(`/platform-accounts/${accountId}`, { method: "DELETE" });
            if (appPrefs.dataset.editingAccountId === accountId) {
              delete appPrefs.dataset.editingAccountId;
            }
            await hydrateSettings();
          } catch (error) {
            alert(formatRequestError(error, translate("common.requestFailed")));
          }
        });
      });

      const userForm = document.getElementById("user-access-form");
      if (userForm && !userForm.dataset.bound) {
        userForm.dataset.bound = "true";
        userForm.addEventListener("submit", async (event) => {
          event.preventDefault();
          const formData = new FormData(userForm);
          const userId = formData.get("user_id") ? Number(formData.get("user_id")) : null;
          const password = String(formData.get("password") || "").trim();
          const userToastContainer = userForm.closest("section");
          if (!userId && password.length < 8) {
            showSystemToast({
              tone: "danger",
              title: ui.userCreateFailed,
              body: getLocalizedUserManagementMessage("passwordTooShort", ui.missingPassword),
              icon: "error",
              container: userToastContainer,
            });
            return;
          }
          const payload = {
            full_name: String(formData.get("full_name") || "").trim(),
            role: String(formData.get("role") || "vendor"),
            is_active: qs('input[name="is_active"]', userForm)?.checked || false,
            assigned_platform_account_ids: qsa('input[name="assigned_platform_account_ids"]:checked', userForm).map((input) => Number(input.value)),
          };
          if (!userId) {
            payload.username = String(formData.get("username") || "").trim();
            payload.password = password;
          } else {
            payload.password = password || null;
          }

          try {
            if (userId) {
              await api(`/users/${userId}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
              });
            } else {
              await api("/users", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
              });
            }
            delete appPrefs.dataset.editingUserId;
            await hydrateSettings();
          } catch (error) {
            showUserManagementErrorToast(error, userId ? ui.userUpdateFailed : ui.userCreateFailed, userToastContainer);
          }
        });
      }

      const userCancelButton = document.getElementById("user-access-cancel");
      if (userCancelButton && !userCancelButton.dataset.bound) {
        userCancelButton.dataset.bound = "true";
        userCancelButton.addEventListener("click", async () => {
          delete appPrefs.dataset.editingUserId;
          await hydrateSettings();
        });
      }

      qsa("[data-user-edit]", appPrefs).forEach((button) => {
        if (button.dataset.bound) return;
        button.dataset.bound = "true";
        button.addEventListener("click", async () => {
          appPrefs.dataset.editingUserId = button.getAttribute("data-user-edit");
          await hydrateSettings();
        });
      });
    }

    const securityCard = qsa("section")[3];
    if (securityCard) {
      const labels = qsa(".text-sm.font-semibold", securityCard);
      if (labels[0]) labels[0].textContent = translate("settingsPage.changePassword");
      if (labels[1]) labels[1].textContent = translate("settingsPage.twoFactor");

      const hints = qsa(".text-\\[11px\\].text-on-surface-variant", securityCard);
      if (hints[0]) hints[0].textContent = translate("settingsPage.lastChanged");
      if (hints[1]) hints[1].textContent = translate("settingsPage.twoFactorActive");

      const badge = qs(".bg-tertiary-container", securityCard);
      if (badge) badge.textContent = `${dashboard.active_platforms} ${translate("settingsPage.enabled")}`;

      const passwordButton = qs("button.text-primary", securityCard);
      if (passwordButton) {
        passwordButton.textContent = currentLanguage === "en" ? "Update" : "修改";
        if (!passwordButton.dataset.bound) {
          passwordButton.dataset.bound = "true";
          passwordButton.addEventListener("click", async () => {
            const oldPassword = window.prompt(currentLanguage === "en" ? "Enter current password" : "请输入当前密码");
            if (!oldPassword) return;
            const newPassword = window.prompt(currentLanguage === "en" ? "Enter new password (min 8 chars)" : "请输入新密码（至少 8 位）");
            if (!newPassword) return;
            if (newPassword.length < 8) {
              alert(currentLanguage === "en" ? "Password must be at least 8 characters." : "新密码至少需要 8 位。");
              return;
            }
            const confirmPassword = window.prompt(currentLanguage === "en" ? "Confirm new password" : "请再次输入新密码");
            if (newPassword !== confirmPassword) {
              alert(currentLanguage === "en" ? "The two passwords do not match." : "两次输入的新密码不一致。");
              return;
            }

            try {
              const result = await api("/auth/change-password", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                  old_password: oldPassword,
                  new_password: newPassword,
                }),
              });
              alert(result?.message || (currentLanguage === "en" ? "Password updated successfully." : "密码修改成功，请重新登录。"));
              try {
                await api("/auth/logout", { method: "POST", skipAuthRedirect: true });
              } catch (error) {
                console.error(error);
              }
              clearAuthToken();
              redirectToLogin();
            } catch (error) {
              alert(formatRequestError(error, currentLanguage === "en" ? "Failed to change password." : "密码修改失败。"));
            }
          });
        }
      }

      const dangerButton = qs(".w-full.py-2", securityCard);
      if (dangerButton) dangerButton.textContent = translate("settingsPage.deactivateAccount");
    }

    const footer = qsa(".max-w-6xl.mx-auto.mt-12")[0];
    if (footer) {
      const footerTexts = qsa("span.text-\\[11px\\], .text-\\[11px\\].text-outline", footer);
      if (footerTexts[0]) footerTexts[0].textContent = translate("settingsPage.systemStable");
      if (footerTexts[1]) footerTexts[1].textContent = translate("settingsPage.lastLogin");
    }
    applyEnterpriseComponentSkin(document.body);
  }

  hydrateSettings = async function hydrateSettingsRedesigned() {
    const canManagePlatformAccounts = hasPermission("platform_accounts.manage");
    const canManageAi = hasPermission("ai_preprocess.manage");
    const canManageUsers = hasPermission("users.manage");
    const canReadPlatformAccounts = hasPermission("platform_accounts.read") || canManagePlatformAccounts || canManageUsers;
    const preferences = getSettingsPreferences();
    const ui = currentLanguage === "en"
      ? {
          eyebrow: "Operations settings",
          title: "Settings Control Deck",
          subtitle: "A single operating surface for workspace choices, access scope, and administrative controls.",
          searchPlaceholder: "Search settings, users, accounts, permissions",
          localOnly: "Local browser preference",
          profileTitle: "Operator profile",
          profileHint: "Identity is centrally managed. This page focuses on what you can see, change, and delegate.",
          role: "Role",
          scope: "Scope",
          permissions: "Permissions",
          statusActive: "Active",
          statusInactive: "Inactive",
          visibleAccounts: "Visible accounts",
          overviewOrders: "Orders",
          overviewPlatforms: "Live platforms",
          overviewBatches: "Import batches",
          overviewExceptions: "Open exceptions",
          latestRun: "Latest run",
          operationalPulse: "Operational pulse",
          workspaceTitle: "Workspace preferences",
          workspaceHint: "These controls are local to the browser and help each operator keep output and focus consistent.",
          language: "Language",
          interfaceTheme: "Theme mode",
          exportFormat: "Default export",
          exportFormatHint: "Preselected when an export supports multiple formats.",
          notificationTitle: "Attention routing",
          notificationHint: "These toggles are visual planning aids and do not change backend subscriptions.",
          flights: "Flight status updates",
          approvals: "Expense approvals",
          reminders: "Travel reminders",
          themeLight: "Day shift",
          themeLightHint: "Bright surfaces for high-volume daytime work.",
          themeDark: "Night shift",
          themeDarkHint: "Low-glare mode for long operational sessions.",
          themeSystem: "Auto",
          themeSystemHint: "Mirror the device appearance automatically.",
          exportPdf: "PDF brief",
          exportXlsx: "Excel workbook",
          exportJson: "JSON feed",
          accessTitle: "Access topology",
          accessHint: "Platform accounts define vendor visibility, import ownership, and dashboard scope.",
          accountCount: "Account count",
          noAccounts: "No platform accounts are visible in the current scope.",
          importDir: "Import directory",
          syncInterval: "Sync interval",
          readOnlyScope: "Read-only scope",
          statusColumn: "Status",
          adminTitle: "Admin workspace",
          adminHint: "Operational administration is grouped into account design, user scope, and AI preprocessing.",
          noAdminAccess: "Your role can inspect profile and scope, but administrative tools remain hidden.",
          addPlatformAccount: "Platform account",
          addPlatformAccountHint: "Each platform account is both an operational bucket and an access boundary.",
          connectedAccounts: "Connected accounts",
          accountNamePlaceholder: "Example: KKday / Japan line / Team A",
          importDirPlaceholder: "Example: data/imports/kkday-japan",
          savePlatformConfig: "Create account",
          updatePlatformConfig: "Update account",
          cancelEdit: "Cancel",
          editLabel: "Edit",
          deleteAccount: "Delete",
          dangerHint: "Deleting an account also deletes its linked import and order history.",
          userAccessTitle: "User access",
          userAccessHint: "Map users to the same account taxonomy used by operations and vendors.",
          userIdentityTitle: "User profile",
          userIdentityHint: "Create or update the login account, display name, role, password, and status.",
          userAuthorizationTitle: "Account authorization",
          userAuthorizationHint: "Control which platform accounts a vendor user can access.",
          createUser: "Create user",
          updateUser: "Update user",
          noUsers: "No users found.",
          userUsername: "Login username",
          userFullName: "Display name",
          userRole: "Role",
          userPassword: "Password",
          userPasswordEditHint: "Leave blank to keep the current password.",
          userActive: "Enabled",
          userAssignments: "Assigned accounts",
          userAssignmentsHint: "Vendor users only see the checked accounts.",
          roleAdmin: "Administrator",
          roleOperator: "Operator",
          roleVendor: "Vendor",
          allAccounts: "All platform accounts",
          assignedAccounts: "{count} assigned accounts",
          missingPassword: "Password must be at least 8 characters.",
          userCreateFailed: "Failed to create user.",
          userUpdateFailed: "Failed to update user.",
          securityTitle: "Security rail",
          securityHint: "Password rotation is the only self-service security action available here.",
          passwordCardTitle: "Password control",
          passwordCardHint: "Changing the password signs you out immediately and requires a fresh login.",
          changePassword: "Change password",
          sessionTitle: "Active login sessions",
          sessionHint: "Each browser or device keeps its own login. Revoke only the session you want to end.",
          sessionCurrent: "Current session",
          sessionOther: "Other session",
          sessionStarted: "Started",
          sessionLastUsed: "Last used",
          sessionExpires: "Expires",
          sessionIp: "IP",
          sessionRevoke: "Revoke",
          sessionRevokeFailed: "Failed to revoke session.",
          sessionNone: "No active sessions.",
          notAvailable: "Not available",
          helperTitle: "Navigation and guardrails",
          helperHint: "Use these shortcuts to move between sections or search for a specific control.",
          navOverview: "Overview",
          navWorkspace: "Workspace",
          navScope: "Scope",
          navAdmin: "Admin",
          navSecurity: "Security",
          operationalWarningTitle: "Operating note",
          operationalWarningBody: "Keep platform account naming aligned with import directories and vendor assignments to avoid ownership drift.",
          deleteAccountConfirm: "Delete this platform account?",
          passwordPromptCurrent: "Enter current password",
          passwordPromptNew: "Enter new password (min 8 chars)",
          passwordPromptConfirm: "Confirm new password",
          passwordMismatch: "The two passwords do not match.",
          passwordChanged: "Password updated successfully. Please sign in again.",
          passwordChangeFailed: "Failed to change password.",
          searchNoMatch: "No section matched the current search.",
        }
      : currentLanguage === "zh-Hant"
        ? {
            eyebrow: "營運設定",
            title: "設定控制甲板",
            subtitle: "把工作區偏好、權限範圍與管理功能收斂到同一個操作界面。",
            searchPlaceholder: "搜尋設定、使用者、帳號與權限",
            localOnly: "僅影響目前瀏覽器",
            profileTitle: "操作檔案",
            profileHint: "身份由管理端維護，這裡聚焦在你目前可見、可調整、可分派的控制項。",
            role: "角色",
            scope: "範圍",
            permissions: "權限",
            statusActive: "啟用",
            statusInactive: "停用",
            visibleAccounts: "可見帳號",
            overviewOrders: "訂單數",
            overviewPlatforms: "啟用平台",
            overviewBatches: "匯入批次",
            overviewExceptions: "待處理異常",
            latestRun: "最近任務",
            operationalPulse: "營運狀態",
            workspaceTitle: "工作區偏好",
            workspaceHint: "以下控制僅作用於目前瀏覽器，方便每位操作人員維持一致的輸出與節奏。",
            language: "語言",
            interfaceTheme: "主題模式",
            exportFormat: "預設匯出",
            exportFormatHint: "當匯出支援多種格式時，會預先帶入這個值。",
            notificationTitle: "提醒焦點",
            notificationHint: "這些切換只作為本地視覺提示，不會變更後端通知訂閱。",
            flights: "航班狀態更新",
            approvals: "費用審批提醒",
            reminders: "行程提醒",
            themeLight: "白班",
            themeLightHint: "適合白天高頻操作的明亮界面。",
            themeDark: "夜班",
            themeDarkHint: "降低眩光，適合長時間值守。",
            themeSystem: "自動",
            themeSystemHint: "自動跟隨裝置外觀。",
            exportPdf: "PDF 簡報",
            exportXlsx: "Excel 活頁簿",
            exportJson: "JSON 資料",
            accessTitle: "權限拓撲",
            accessHint: "平台帳號同時決定供應商可見範圍、匯入歸屬與看板過濾邏輯。",
            accountCount: "帳號數量",
            noAccounts: "目前範圍內沒有可見的平台帳號。",
            importDir: "匯入目錄",
            syncInterval: "同步週期",
            readOnlyScope: "唯讀範圍",
            statusColumn: "狀態",
            adminTitle: "管理工作區",
            adminHint: "管理功能分成帳號設計、使用者授權與 AI 預處理三塊操作面板。",
            noAdminAccess: "你的角色可查看個人範圍，但管理工具不會顯示。",
            addPlatformAccount: "平台帳號",
            addPlatformAccountHint: "每個平台帳號既是營運容器，也是授權邊界。",
            connectedAccounts: "已連接帳號",
            accountNamePlaceholder: "例如：KKday / 日本線 / A 組",
            importDirPlaceholder: "例如：data/imports/kkday-japan",
            savePlatformConfig: "建立帳號",
            updatePlatformConfig: "更新帳號",
            cancelEdit: "取消",
            editLabel: "編輯",
            deleteAccount: "刪除",
            dangerHint: "刪除平台帳號會連帶刪除其匯入與訂單歷史。",
            userAccessTitle: "使用者授權",
            userAccessHint: "讓使用者與供應商都遵循同一套平台帳號分類。",
            userIdentityTitle: "使用者資料",
            userIdentityHint: "建立或更新登入帳號、顯示名稱、角色、密碼與啟用狀態。",
            userAuthorizationTitle: "帳號授權",
            userAuthorizationHint: "控制供應商使用者可以存取哪些平台帳號。",
            createUser: "建立使用者",
            updateUser: "更新使用者",
            noUsers: "目前沒有使用者。",
            userUsername: "登入帳號",
            userFullName: "顯示名稱",
            userRole: "角色",
            userPassword: "密碼",
            userPasswordEditHint: "留空表示沿用目前密碼。",
            userActive: "啟用",
            userAssignments: "授權帳號",
            userAssignmentsHint: "供應商使用者只能看到勾選帳號的資料。",
            roleAdmin: "管理員",
            roleOperator: "營運人員",
            roleVendor: "供應商",
            allAccounts: "全部平台帳號",
            assignedAccounts: "已授權 {count} 個帳號",
            missingPassword: "密碼至少需要 8 碼。",
            userCreateFailed: "建立使用者失敗。",
            userUpdateFailed: "更新使用者失敗。",
            securityTitle: "安全側欄",
            securityHint: "目前唯一可自助處理的安全操作是修改密碼。",
            passwordCardTitle: "密碼控制",
            passwordCardHint: "修改密碼後會立即登出，必須重新登入。",
            changePassword: "修改密碼",
            sessionTitle: "目前登入工作階段",
            sessionHint: "每個瀏覽器或裝置都會保留自己的登入狀態，只撤銷你要結束的工作階段。",
            sessionCurrent: "目前工作階段",
            sessionOther: "其他工作階段",
            sessionStarted: "開始時間",
            sessionLastUsed: "最後使用",
            sessionExpires: "到期時間",
            sessionIp: "IP",
            sessionRevoke: "撤銷",
            sessionRevokeFailed: "撤銷工作階段失敗。",
            sessionNone: "目前沒有登入工作階段。",
            notAvailable: "無資料",
            helperTitle: "導航與規則",
            helperHint: "可用右側捷徑快速跳轉，或透過搜尋聚焦到特定設定。",
            navOverview: "總覽",
            navWorkspace: "工作區",
            navScope: "範圍",
            navAdmin: "管理",
            navSecurity: "安全",
            operationalWarningTitle: "操作提醒",
            operationalWarningBody: "平台帳號命名必須與匯入目錄、供應商授權保持一致，避免資料歸屬漂移。",
            deleteAccountConfirm: "確認刪除這個平台帳號嗎？",
            passwordPromptCurrent: "請輸入目前密碼",
            passwordPromptNew: "請輸入新密碼（至少 8 碼）",
            passwordPromptConfirm: "請再次輸入新密碼",
            passwordMismatch: "兩次輸入的新密碼不一致。",
            passwordChanged: "密碼修改成功，請重新登入。",
            passwordChangeFailed: "密碼修改失敗。",
            searchNoMatch: "沒有區塊符合目前的搜尋條件。",
          }
        : {
            eyebrow: "运营设置",
            title: "设置控制甲板",
            subtitle: "把工作区偏好、权限范围和管理功能收敛到同一个操作界面。",
            searchPlaceholder: "搜索设置、用户、账号和权限",
            localOnly: "仅影响当前浏览器",
            profileTitle: "操作档案",
            profileHint: "身份由管理端维护，这里只聚焦你当前可见、可调整、可分派的控制项。",
            role: "角色",
            scope: "范围",
            permissions: "权限",
            statusActive: "启用",
            statusInactive: "停用",
            visibleAccounts: "可见账号",
            overviewOrders: "订单数",
            overviewPlatforms: "启用平台",
            overviewBatches: "导入批次",
            overviewExceptions: "待处理异常",
            latestRun: "最近任务",
            operationalPulse: "运营状态",
            workspaceTitle: "工作区偏好",
            workspaceHint: "以下控制只作用于当前浏览器，方便每位操作人员维持一致的输出和节奏。",
            language: "语言",
            interfaceTheme: "主题模式",
            exportFormat: "默认导出",
            exportFormatHint: "当导出支持多种格式时，会预先带入这个值。",
            notificationTitle: "提醒焦点",
            notificationHint: "这些切换只作为本地视觉提示，不会修改后端通知订阅。",
            flights: "航班状态更新",
            approvals: "费用审批提醒",
            reminders: "行程提醒",
            themeLight: "白班",
            themeLightHint: "适合白天高频操作的明亮界面。",
            themeDark: "夜班",
            themeDarkHint: "降低眩光，适合长时间值守。",
            themeSystem: "自动",
            themeSystemHint: "自动跟随设备外观。",
            exportPdf: "PDF 简报",
            exportXlsx: "Excel 工作簿",
            exportJson: "JSON 数据",
            accessTitle: "权限拓扑",
            accessHint: "平台账号同时决定供应商可见范围、导入归属和看板过滤逻辑。",
            accountCount: "账号数量",
            noAccounts: "当前范围内没有可见的平台账号。",
            importDir: "导入目录",
            syncInterval: "同步周期",
            readOnlyScope: "只读范围",
            statusColumn: "状态",
            adminTitle: "管理工作区",
            adminHint: "管理功能拆成账号设计、用户授权和 AI 预处理三块操作面板。",
            noAdminAccess: "你的角色可以查看个人范围，但管理工具不会显示。",
            addPlatformAccount: "平台账号",
            addPlatformAccountHint: "每个平台账号既是运营容器，也是授权边界。",
            connectedAccounts: "已连接账号",
            accountNamePlaceholder: "例如：KKday / 日本线 / A 组",
            importDirPlaceholder: "例如：data/imports/kkday-japan",
            savePlatformConfig: "创建账号",
            updatePlatformConfig: "更新账号",
            cancelEdit: "取消",
            editLabel: "编辑",
            deleteAccount: "删除",
            dangerHint: "删除平台账号会连带删除其导入和订单历史。",
            userAccessTitle: "用户授权",
            userAccessHint: "让用户与供应商都遵循同一套平台账号分类。",
            userIdentityTitle: "用户资料",
            userIdentityHint: "创建或更新登录账号、显示名称、角色、密码与启用状态。",
            userAuthorizationTitle: "账号授权",
            userAuthorizationHint: "控制供应商用户可以访问哪些平台账号。",
            createUser: "创建用户",
            updateUser: "更新用户",
            noUsers: "当前没有用户。",
            userUsername: "登录账号",
            userFullName: "显示名称",
            userRole: "角色",
            userPassword: "密码",
            userPasswordEditHint: "留空表示沿用当前密码。",
            userActive: "启用",
            userAssignments: "授权账号",
            userAssignmentsHint: "供应商用户只能看到勾选账号的数据。",
            roleAdmin: "管理员",
            roleOperator: "运营人员",
            roleVendor: "供应商",
            allAccounts: "全部平台账号",
            assignedAccounts: "已授权 {count} 个账号",
            missingPassword: "密码至少需要 8 位。",
            userCreateFailed: "创建用户失败。",
            userUpdateFailed: "更新用户失败。",
            securityTitle: "安全侧栏",
            securityHint: "当前唯一可自助处理的安全操作是修改密码。",
            passwordCardTitle: "密码控制",
            passwordCardHint: "修改密码后会立即登出，必须重新登录。",
            changePassword: "修改密码",
            sessionTitle: "当前登录会话",
            sessionHint: "每个浏览器或设备都会保留自己的登录状态，只撤销你要结束的会话。",
            sessionCurrent: "当前会话",
            sessionOther: "其他会话",
            sessionStarted: "开始时间",
            sessionLastUsed: "最后使用",
            sessionExpires: "到期时间",
            sessionIp: "IP",
            sessionRevoke: "撤销",
            sessionRevokeFailed: "撤销会话失败。",
            sessionNone: "当前没有登录会话。",
            notAvailable: "暂无数据",
            helperTitle: "导航与规则",
            helperHint: "可以用右侧捷径快速跳转，或者通过搜索聚焦到特定设置。",
            navOverview: "总览",
            navWorkspace: "工作区",
            navScope: "范围",
            navAdmin: "管理",
            navSecurity: "安全",
            operationalWarningTitle: "操作提醒",
            operationalWarningBody: "平台账号命名必须和导入目录、供应商授权保持一致，避免数据归属漂移。",
            deleteAccountConfirm: "确认删除这个平台账号吗？",
            passwordPromptCurrent: "请输入当前密码",
            passwordPromptNew: "请输入新密码（至少 8 位）",
            passwordPromptConfirm: "请再次输入新密码",
            passwordMismatch: "两次输入的新密码不一致。",
            passwordChanged: "密码修改成功，请重新登录。",
            passwordChangeFailed: "密码修改失败。",
            searchNoMatch: "没有区块符合当前搜索条件。",
          };

    const roleOptions = [
      { value: "admin", label: ui.roleAdmin },
      { value: "operator", label: ui.roleOperator },
      { value: "vendor", label: ui.roleVendor },
    ];
    Object.assign(ui, {
      sessionTitle: ui.sessionTitle || "Session activity",
      sessionHint: ui.sessionHint || "Session state is unavailable.",
      sessionCurrent: ui.sessionCurrent || "Current",
      sessionOther: ui.sessionOther || "Other",
      sessionStarted: ui.sessionStarted || "Started",
      sessionLastUsed: ui.sessionLastUsed || "Last used",
      sessionExpires: ui.sessionExpires || "Expires",
      sessionIp: ui.sessionIp || "IP",
      sessionRevoke: ui.sessionRevoke || "Revoke",
      sessionRevokeFailed: ui.sessionRevokeFailed || "Session revoke failed.",
      sessionNone: ui.sessionNone || "No sessions.",
    });
    Object.assign(ui, {
      permissionDescriptions: ui.permissionDescriptions || (currentLanguage === "en"
        ? {
            "ai_preprocess.manage": "Can configure AI import preprocessing providers, models, and runtime options.",
            "dashboard.view": "Can view the operating dashboard and high-level order signals.",
            "email.manage": "Can manage mailbox synchronization, review events, and outbox work.",
            "fulfillment.view": "Can open fulfillment queues and review handling status.",
            "imports.manage": "Can upload import files and manage preprocessing batches.",
            "orders.export": "Can export order data from visible accounts.",
            "orders.view": "Can read order records within the current account scope.",
            "platform_accounts.manage": "Can create, update, and remove platform accounts.",
            "platform_accounts.read": "Can inspect platform account configuration and sync boundaries.",
            "settings.view": "Can open settings and review the current access scope.",
            "stats.view": "Can view order statistics and change history.",
            "users.manage": "Can manage users, roles, and account assignments.",
          }
        : currentLanguage === "zh-Hant"
          ? {
              "ai_preprocess.manage": "\u53ef\u8abf\u6574 AI \u532f\u5165\u9810\u8655\u7406\u7684\u670d\u52d9\u5546\u3001\u6a21\u578b\u548c\u57f7\u884c\u9078\u9805\u3002",
              "dashboard.view": "\u53ef\u67e5\u770b\u71df\u904b\u5100\u8868\u677f\u8207\u8a02\u55ae\u6982\u6cc1\u3002",
              "email.manage": "\u53ef\u7ba1\u7406\u90f5\u7bb1\u540c\u6b65\u3001\u4e8b\u4ef6\u5be9\u95b1\u8207\u5bc4\u4ef6\u5de5\u4f5c\u3002",
              "fulfillment.view": "\u53ef\u958b\u555f\u5c65\u7d04\u8655\u7406\u4f47\u5217\u4e26\u67e5\u770b\u8655\u7406\u72c0\u614b\u3002",
              "imports.manage": "\u53ef\u4e0a\u50b3\u532f\u5165\u6a94\u6848\u4e26\u7ba1\u7406\u9810\u8655\u7406\u6279\u6b21\u3002",
              "orders.export": "\u53ef\u532f\u51fa\u76ee\u524d\u53ef\u898b\u5e33\u865f\u7684\u8a02\u55ae\u8cc7\u6599\u3002",
              "orders.view": "\u53ef\u8b80\u53d6\u76ee\u524d\u5e33\u865f\u7bc4\u570d\u5167\u7684\u8a02\u55ae\u8a18\u9304\u3002",
              "platform_accounts.manage": "\u53ef\u65b0\u589e\u3001\u66f4\u65b0\u6216\u522a\u9664\u5e73\u53f0\u5e33\u865f\u3002",
              "platform_accounts.read": "\u53ef\u67e5\u770b\u5e73\u53f0\u5e33\u865f\u914d\u7f6e\u8207\u540c\u6b65\u908a\u754c\u3002",
              "settings.view": "\u53ef\u958b\u555f\u8a2d\u5b9a\u4e26\u67e5\u770b\u76ee\u524d\u7684\u6b0a\u9650\u7bc4\u570d\u3002",
              "stats.view": "\u53ef\u67e5\u770b\u8a02\u55ae\u7d71\u8a08\u8207\u8b8a\u66f4\u6b77\u7a0b\u3002",
              "users.manage": "\u53ef\u7ba1\u7406\u4f7f\u7528\u8005\u3001\u89d2\u8272\u8207\u5e33\u865f\u6388\u6b0a\u3002",
            }
          : {
              "ai_preprocess.manage": "\u53ef\u8c03\u6574 AI \u5bfc\u5165\u9884\u5904\u7406\u7684\u670d\u52a1\u5546\u3001\u6a21\u578b\u548c\u6267\u884c\u9009\u9879\u3002",
              "dashboard.view": "\u53ef\u67e5\u770b\u8fd0\u8425\u4eea\u8868\u76d8\u4e0e\u8ba2\u5355\u6982\u51b5\u3002",
              "email.manage": "\u53ef\u7ba1\u7406\u90ae\u7bb1\u540c\u6b65\u3001\u4e8b\u4ef6\u5ba1\u9605\u4e0e\u53d1\u4ef6\u5de5\u4f5c\u3002",
              "fulfillment.view": "\u53ef\u6253\u5f00\u5c65\u7ea6\u5904\u7406\u961f\u5217\u5e76\u67e5\u770b\u5904\u7406\u72b6\u6001\u3002",
              "imports.manage": "\u53ef\u4e0a\u4f20\u5bfc\u5165\u6587\u4ef6\u5e76\u7ba1\u7406\u9884\u5904\u7406\u6279\u6b21\u3002",
              "orders.export": "\u53ef\u5bfc\u51fa\u5f53\u524d\u53ef\u89c1\u8d26\u53f7\u7684\u8ba2\u5355\u6570\u636e\u3002",
              "orders.view": "\u53ef\u8bfb\u53d6\u5f53\u524d\u8d26\u53f7\u8303\u56f4\u5185\u7684\u8ba2\u5355\u8bb0\u5f55\u3002",
              "platform_accounts.manage": "\u53ef\u65b0\u589e\u3001\u66f4\u65b0\u6216\u5220\u9664\u5e73\u53f0\u8d26\u53f7\u3002",
              "platform_accounts.read": "\u53ef\u67e5\u770b\u5e73\u53f0\u8d26\u53f7\u914d\u7f6e\u4e0e\u540c\u6b65\u8fb9\u754c\u3002",
              "settings.view": "\u53ef\u6253\u5f00\u8bbe\u7f6e\u5e76\u67e5\u770b\u5f53\u524d\u7684\u6743\u9650\u8303\u56f4\u3002",
              "stats.view": "\u53ef\u67e5\u770b\u8ba2\u5355\u7edf\u8ba1\u4e0e\u53d8\u66f4\u5386\u7a0b\u3002",
              "users.manage": "\u53ef\u7ba1\u7406\u7528\u6237\u3001\u89d2\u8272\u4e0e\u8d26\u53f7\u6388\u6743\u3002",
            }),
      permissionLabels: ui.permissionLabels || (currentLanguage === "en"
        ? {
            "ai_preprocess.manage": "AI preprocessing",
            "dashboard.view": "Dashboard",
            "email.manage": "Email workflow",
            "fulfillment.view": "Fulfillment",
            "imports.manage": "Imports",
            "orders.export": "Order export",
            "orders.view": "Order access",
            "platform_accounts.manage": "Manage accounts",
            "platform_accounts.read": "Account config",
            "settings.view": "Settings",
            "stats.view": "Statistics",
            "users.manage": "User admin",
          }
        : currentLanguage === "zh-Hant"
          ? {
              "ai_preprocess.manage": "AI \u9810\u8655\u7406",
              "dashboard.view": "\u5100\u8868\u677f",
              "email.manage": "\u90f5\u4ef6\u5de5\u4f5c",
              "fulfillment.view": "\u5c65\u7d04\u4e2d\u5fc3",
              "imports.manage": "\u8a02\u55ae\u532f\u5165",
              "orders.export": "\u8a02\u55ae\u532f\u51fa",
              "orders.view": "\u8a02\u55ae\u67e5\u770b",
              "platform_accounts.manage": "\u5e33\u865f\u7ba1\u7406",
              "platform_accounts.read": "\u5e33\u865f\u914d\u7f6e",
              "settings.view": "\u8a2d\u5b9a\u9801",
              "stats.view": "\u8a02\u55ae\u7d71\u8a08",
              "users.manage": "\u4f7f\u7528\u8005\u7ba1\u7406",
            }
          : {
              "ai_preprocess.manage": "AI \u9884\u5904\u7406",
              "dashboard.view": "\u4eea\u8868\u76d8",
              "email.manage": "\u90ae\u4ef6\u5de5\u4f5c",
              "fulfillment.view": "\u5c65\u7ea6\u4e2d\u5fc3",
              "imports.manage": "\u8ba2\u5355\u5bfc\u5165",
              "orders.export": "\u8ba2\u5355\u5bfc\u51fa",
              "orders.view": "\u8ba2\u5355\u67e5\u770b",
              "platform_accounts.manage": "\u8d26\u53f7\u7ba1\u7406",
              "platform_accounts.read": "\u8d26\u53f7\u914d\u7f6e",
              "settings.view": "\u8bbe\u7f6e\u9875",
              "stats.view": "\u8ba2\u5355\u7edf\u8ba1",
              "users.manage": "\u7528\u6237\u7ba1\u7406",
            }),
      permissionFallback: ui.permissionFallback || (currentLanguage === "en"
        ? "Can use the additional access item: {permission}."
        : currentLanguage === "zh-Hant"
          ? "\u53ef\u4f7f\u7528\u984d\u5916\u6b0a\u9650\u9805\u76ee\uff1a{permission}\u3002"
          : "\u53ef\u4f7f\u7528\u989d\u5916\u6743\u9650\u9879\u76ee\uff1a{permission}\u3002"),
    });
    const [dashboard, accounts, aiPreprocessSettings, aiModelOptionsResponse, users, sessions] = await Promise.all([
      api("/dashboard"),
      canReadPlatformAccounts ? api("/platform-accounts") : Promise.resolve([]),
      canManageAi ? api("/ai-preprocess-settings") : Promise.resolve(null),
      canManageAi ? api("/ai-model-options?include_disabled=true") : Promise.resolve([]),
      canManageUsers ? api("/users") : Promise.resolve([]),
      api("/auth/sessions"),
    ]);
    const aiModelOptionsFromApi = Array.isArray(aiModelOptionsResponse) ? aiModelOptionsResponse : [];

    document.title = `${translate("common.executiveWayfarer")} | ${ui.title}`;

    const heroEyebrow = document.getElementById("settings-eyebrow");
    const heroTitle = document.getElementById("settings-page-title");
    const heroSubtitle = document.getElementById("settings-page-subtitle");
    const heroMetaTitle = document.getElementById("settings-hero-meta-title");
    const heroMeta = document.getElementById("settings-hero-meta");
    const overviewPanel = document.getElementById("settings-overview-panel");
    const workspacePanel = document.getElementById("settings-workspace-panel");
    const adminPanel = document.getElementById("settings-admin-panel");
    const securityPanel = document.getElementById("settings-security-panel");
    const helperPanel = document.getElementById("settings-helper-panel");
    const searchInput = qs("[data-settings-search]");
    const visibleAccounts = currentUser?.role === "vendor"
      ? accounts.filter((account) => (currentUser.assigned_platform_account_ids || []).includes(account.id))
      : accounts;
    const currentScopeLabel = currentUser?.role === "vendor"
      ? ui.assignedAccounts.replace("{count}", String(currentUser.assigned_platform_account_ids?.length || 0))
      : ui.allAccounts;
    const currentPermissions = getUserPermissions(currentUser);
    const editingAccountId = adminPanel?.dataset.editingAccountId ? Number(adminPanel.dataset.editingAccountId) : null;
    const editingUserId = adminPanel?.dataset.editingUserId ? Number(adminPanel.dataset.editingUserId) : null;
    const editingAccount = accounts.find((item) => item.id === editingAccountId) || null;
    const editingUser = users.find((item) => item.id === editingUserId) || null;
    const recentStatuses = Object.entries(dashboard.recent_order_statuses || {}).slice(0, 6);
    const activeSessions = Array.isArray(sessions) ? sessions : [];
    const aiApiKeyVisibleIcon = '<svg viewBox="0 0 24 24" aria-hidden="true" class="h-4 w-4"><path fill="currentColor" d="M12 5c5 0 8.73 3.11 10.5 8C20.73 17.89 17 21 12 21s-8.73-3.11-10.5-8C3.27 8.11 7 5 12 5Zm0 2c-3.95 0-6.79 2.54-8.33 6C5.21 16.46 8.05 19 12 19s6.79-2.54 8.33-6C18.79 9.54 15.95 7 12 7Zm0 2.5a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7Zm0 2a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Z"/></svg>';
    const aiApiKeyHiddenIcon = '<svg viewBox="0 0 24 24" aria-hidden="true" class="h-4 w-4"><path fill="currentColor" d="M2.3 3.7 3.7 2.3l18 18-1.4 1.4-3.05-3.05A11.4 11.4 0 0 1 12 20C7 20 3.27 16.89 1.5 12a12.8 12.8 0 0 1 4.14-5.74L2.3 3.7ZM7.1 7.72A10.38 10.38 0 0 0 3.67 12C5.2 15.46 8.04 18 12 18c1.35 0 2.57-.3 3.65-.83l-2.1-2.1A3.5 3.5 0 0 1 8.93 10.45L7.1 7.72ZM12 4c5 0 8.73 3.11 10.5 8a12.72 12.72 0 0 1-2.52 3.96l-1.42-1.42A10.42 10.42 0 0 0 20.33 12C18.8 8.54 15.96 6 12 6c-.77 0-1.51.1-2.21.29L8.22 4.72A11.65 11.65 0 0 1 12 4Zm0 4.5a3.5 3.5 0 0 1 3.5 3.5c0 .39-.06.76-.18 1.1L10.9 8.68c.34-.12.71-.18 1.1-.18Z"/></svg>';

    const sectionConfig = [
      { element: overviewPanel, title: ui.navOverview },
      { element: workspacePanel, title: ui.navWorkspace },
      { element: adminPanel, title: ui.navAdmin },
      { element: securityPanel, title: ui.navSecurity },
      { element: helperPanel, title: ui.helperTitle },
    ];

    const renderThemeButton = (value, label, hint) => {
      const active = preferences.theme === value;
      return `
        <button
          type="button"
          data-setting-theme="${value}"
          aria-pressed="${active ? "true" : "false"}"
          class="rounded-[1.35rem] border px-4 py-4 text-left transition-all ${active ? "border-primary/30 bg-primary/10 text-on-surface shadow-[0_12px_28px_rgba(37,93,173,0.16)]" : "border-outline-variant/20 bg-white/78 text-on-surface hover:border-primary/20 hover:bg-primary/5 dark:bg-slate-950/60"}"
        >
          <span class="block text-sm font-semibold">${label}</span>
          <span class="mt-1 block text-xs leading-5 text-on-surface-variant">${hint}</span>
        </button>
      `;
    };

    const renderSectionHeader = (eyebrow, title, hint) => `
      <div class="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
        <div class="max-w-3xl">
          <p class="text-[11px] font-semibold uppercase tracking-[0.32em] text-primary/70">${eyebrow}</p>
          <h3 class="mt-3 text-2xl font-extrabold tracking-[-0.03em] text-on-surface">${title}</h3>
          <p class="mt-3 text-sm leading-7 text-on-surface-variant">${hint}</p>
        </div>
      </div>
    `;

    const renderMetricCard = (label, value, tone = "default") => {
      void tone;
      const toneClass = "border-outline-variant/20 bg-white/72 dark:bg-slate-950/60";
      return `
        <div class="rounded-[1.4rem] border ${toneClass} p-5">
          <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-on-surface-variant">${label}</p>
          <p class="mt-3 text-3xl font-extrabold tracking-[-0.03em] text-on-surface">${value}</p>
        </div>
      `;
    };

    const getPermissionDescription = (permission) => (
      ui.permissionDescriptions[permission] || ui.permissionFallback.replace("{permission}", permission)
    );

    const getPermissionLabel = (permission) => (
      ui.permissionLabels[permission] || permission
    );

    const renderPermissionDescriptions = (permissions) => {
      if (!permissions.length) {
        return `<p class="text-sm text-on-surface-variant">${ui.notAvailable}</p>`;
      }
      return `
        <div class="grid gap-2 [grid-template-columns:repeat(auto-fit,minmax(7rem,1fr))]">
          ${permissions.map((permission) => {
            const label = getPermissionLabel(permission);
            const description = getPermissionDescription(permission);
            return `
              <span
                tabindex="0"
                class="group relative inline-flex min-h-[2.25rem] w-full items-center gap-2 rounded-xl border border-outline-variant/20 bg-white/78 px-3 py-2 text-xs font-semibold text-on-surface-variant shadow-[0_8px_18px_rgba(15,23,42,0.035)] transition-colors hover:border-primary/25 hover:bg-surface-container-low focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/20 dark:bg-slate-950/40"
                aria-label="${escapeHtml(description)}"
              >
                <span class="material-symbols-outlined text-[0.95rem] leading-none text-primary/65">check_circle</span>
                <span>${escapeHtml(label)}</span>
                <span class="pointer-events-none absolute bottom-full left-1/2 z-30 mb-2 hidden w-64 -translate-x-1/2 rounded-xl border border-outline-variant/20 bg-white px-3 py-2 text-left text-xs font-medium leading-5 text-on-surface-variant shadow-settings-card group-hover:block group-focus:block dark:bg-slate-950">
                  ${escapeHtml(description)}
                </span>
              </span>
            `;
          }).join("")}
        </div>
      `;
    };

    const renderImportDirectoryButton = (importDir) => {
      const normalizedImportDir = String(importDir || "").trim();
      const tooltipText = normalizedImportDir || ui.notAvailable;
      return `
        <button
          type="button"
          class="stitch-settings-import-chip${normalizedImportDir ? "" : " is-empty"}"
          data-import-dir="${escapeHtml(tooltipText)}"
          title="${escapeHtml(tooltipText)}"
          aria-label="${escapeHtml(`${ui.importDir}: ${tooltipText}`)}"
        >
          <span class="material-symbols-outlined stitch-settings-import-chip-icon">${normalizedImportDir ? "folder_open" : "folder_off"}</span>
          <span class="stitch-settings-import-chip-label">${escapeHtml(ui.importDir)}</span>
        </button>
      `;
    };

    if (heroEyebrow) heroEyebrow.textContent = ui.eyebrow;
    if (heroTitle) heroTitle.textContent = ui.title;
    if (heroSubtitle) heroSubtitle.textContent = ui.subtitle;
    if (heroMetaTitle) heroMetaTitle.textContent = ui.operationalPulse;
    if (heroMeta) {
      heroMeta.innerHTML = `
        <span class="rounded-full border border-primary/20 bg-primary/10 px-3 py-2 text-[11px] font-semibold uppercase tracking-[0.22em] text-primary">${getRoleLabel(currentUser?.role || "operator")}</span>
        <span class="rounded-full border border-outline-variant/20 bg-white/80 px-3 py-2 text-xs text-on-surface-variant dark:bg-slate-950/70">${ui.scope}: ${currentScopeLabel}</span>
        <span class="rounded-full border border-outline-variant/20 bg-white/80 px-3 py-2 text-xs text-on-surface-variant dark:bg-slate-950/70">${ui.visibleAccounts}: ${visibleAccounts.length}</span>
        <span class="rounded-full border border-outline-variant/20 bg-white/80 px-3 py-2 text-xs text-on-surface-variant dark:bg-slate-950/70">${ui.overviewPlatforms}: ${dashboard.active_platforms ?? 0}</span>
      `;
    }
    if (searchInput) {
      searchInput.placeholder = ui.searchPlaceholder;
    }

    if (overviewPanel) {
      overviewPanel.innerHTML = `
        ${renderSectionHeader(ui.navOverview, ui.profileTitle, ui.profileHint)}
        <div class="mt-7 grid gap-5 xl:grid-cols-[1.15fr,0.85fr]">
          <div class="overflow-hidden rounded-[1.6rem] border border-primary/15 bg-[linear-gradient(135deg,rgba(255,255,255,0.90),rgba(234,242,255,0.92))] p-6 dark:bg-[linear-gradient(135deg,rgba(18,28,43,0.92),rgba(9,16,27,0.98))]">
            <div class="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.profileTitle}</p>
                <h4 class="mt-3 text-3xl font-extrabold tracking-[-0.03em] text-on-surface">${escapeHtml(currentUser?.full_name || currentUser?.username || "")}</h4>
                <p class="mt-2 text-sm text-on-surface-variant">${escapeHtml(currentUser?.username || "")}</p>
              </div>
              <span class="rounded-full px-3 py-1.5 text-xs font-semibold ${currentUser?.is_active ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-200" : "bg-amber-100 text-amber-700 dark:bg-amber-500/15 dark:text-amber-200"}">${currentUser?.is_active ? ui.statusActive : ui.statusInactive}</span>
            </div>
            <div class="mt-6 grid gap-3 md:grid-cols-3">
              <div class="rounded-[1.2rem] border border-outline-variant/20 bg-white/70 p-4 dark:bg-slate-950/45">
                <p class="text-[11px] uppercase tracking-[0.22em] text-on-surface-variant">${ui.role}</p>
                <p class="mt-2 text-base font-semibold text-on-surface">${getRoleLabel(currentUser?.role || "operator")}</p>
              </div>
              <div class="rounded-[1.2rem] border border-outline-variant/20 bg-white/70 p-4 dark:bg-slate-950/45">
                <p class="text-[11px] uppercase tracking-[0.22em] text-on-surface-variant">${ui.scope}</p>
                <p class="mt-2 text-base font-semibold text-on-surface">${currentScopeLabel}</p>
              </div>
              <div class="rounded-[1.2rem] border border-outline-variant/20 bg-white/70 p-4 dark:bg-slate-950/45">
                <p class="text-[11px] uppercase tracking-[0.22em] text-on-surface-variant">${ui.visibleAccounts}</p>
                <p class="mt-2 text-base font-semibold text-on-surface">${visibleAccounts.length}</p>
              </div>
            </div>
            <div class="mt-6 rounded-[1.35rem] border border-outline-variant/20 bg-white/74 p-4 dark:bg-slate-950/50">
              <p class="text-[11px] uppercase tracking-[0.22em] text-on-surface-variant">${ui.permissions}</p>
              <div class="mt-3">
                ${renderPermissionDescriptions(currentPermissions)}
              </div>
            </div>
          </div>
          <div class="grid gap-4 sm:grid-cols-2 xl:grid-cols-2">
            ${renderMetricCard(ui.overviewOrders, dashboard.order_count ?? 0, "accent")}
            ${renderMetricCard(ui.overviewPlatforms, dashboard.active_platforms ?? 0)}
            ${renderMetricCard(ui.overviewBatches, dashboard.batch_count ?? 0)}
            ${renderMetricCard(ui.overviewExceptions, dashboard.open_exceptions ?? 0, "warm")}
          </div>
        </div>
        <div class="mt-5 rounded-[1.45rem] border border-outline-variant/20 bg-white/72 p-5 dark:bg-slate-950/55">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.latestRun}</p>
              <p class="mt-2 text-sm text-on-surface-variant">${dashboard.latest_run_message ? escapeHtml(dashboard.latest_run_message) : ui.notAvailable}</p>
            </div>
            <span class="rounded-full border border-outline-variant/20 bg-surface-container px-3 py-1.5 text-xs text-on-surface-variant">${dashboard.latest_run_at ? formatDateTime(dashboard.latest_run_at) : ui.notAvailable}</span>
          </div>
          <div class="mt-4 flex flex-wrap gap-2">
            ${recentStatuses.length
              ? recentStatuses.map(([status, value]) => `<span class="rounded-full border border-outline-variant/20 bg-surface-container-low px-3 py-1.5 text-xs text-on-surface-variant">${escapeHtml(status)}: ${value}</span>`).join("")
              : `<span class="text-sm text-on-surface-variant">${ui.notAvailable}</span>`}
          </div>
        </div>
      `;
    }

    if (workspacePanel) {
      workspacePanel.innerHTML = `
        ${renderSectionHeader(ui.navWorkspace, ui.workspaceTitle, ui.workspaceHint)}
        <div class="mt-7 grid gap-5 xl:grid-cols-[0.92fr,1.08fr]">
          <div class="space-y-5">
            <div class="rounded-[1.5rem] border border-outline-variant/20 bg-white/72 p-5 dark:bg-slate-950/55">
              <div class="grid gap-4 md:grid-cols-2">
                <div class="space-y-2">
                  <label for="settings-language-select" class="text-[11px] font-semibold uppercase tracking-[0.24em] text-on-surface-variant">${ui.language}</label>
                  <select id="settings-language-select" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20">
                    <option value="zh-Hans" ${currentLanguage === "zh-Hans" ? "selected" : ""}>简体中文</option>
                    <option value="zh-Hant" ${currentLanguage === "zh-Hant" ? "selected" : ""}>繁體中文</option>
                    <option value="en" ${currentLanguage === "en" ? "selected" : ""}>English</option>
                  </select>
                </div>
                <div class="space-y-2">
                  <label for="settings-export-format" class="text-[11px] font-semibold uppercase tracking-[0.24em] text-on-surface-variant">${ui.exportFormat}</label>
                  <select id="settings-export-format" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20">
                    <option value="xlsx" ${preferences.exportFormat === "xlsx" ? "selected" : ""}>${ui.exportXlsx}</option>
                    <option value="pdf" ${preferences.exportFormat === "pdf" ? "selected" : ""}>${ui.exportPdf}</option>
                    <option value="json" ${preferences.exportFormat === "json" ? "selected" : ""}>${ui.exportJson}</option>
                  </select>
                  <p class="text-xs leading-5 text-on-surface-variant">${ui.exportFormatHint}</p>
                </div>
              </div>
            </div>
            <div class="rounded-[1.5rem] border border-outline-variant/20 bg-white/72 p-5 dark:bg-slate-950/55">
              <div class="flex items-center justify-between gap-4">
                <div>
                  <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.interfaceTheme}</p>
                  <p class="mt-2 text-sm text-on-surface-variant">${ui.localOnly}</p>
                </div>
                <span class="rounded-full border border-outline-variant/20 bg-surface-container px-3 py-1.5 text-xs text-on-surface-variant">${resolveThemePreference(preferences.theme)}</span>
              </div>
              <div class="mt-4 grid gap-3">
                ${renderThemeButton("light", ui.themeLight, ui.themeLightHint)}
                ${renderThemeButton("dark", ui.themeDark, ui.themeDarkHint)}
                ${renderThemeButton("system", ui.themeSystem, ui.themeSystemHint)}
              </div>
            </div>
          </div>
          <div class="rounded-[1.6rem] border border-outline-variant/20 bg-[linear-gradient(180deg,rgba(255,255,255,0.88),rgba(246,248,252,0.96))] p-5 dark:bg-[linear-gradient(180deg,rgba(16,22,35,0.92),rgba(8,12,20,0.98))]">
            <div class="flex items-center justify-between gap-4">
              <div>
                <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.notificationTitle}</p>
                <p class="mt-2 text-sm leading-6 text-on-surface-variant">${ui.notificationHint}</p>
              </div>
              <span class="rounded-full border border-outline-variant/20 bg-surface-container px-3 py-1.5 text-xs text-on-surface-variant">${ui.localOnly}</span>
            </div>
            <div class="mt-5 space-y-3">
              ${[
                { key: "flights", label: ui.flights },
                { key: "approvals", label: ui.approvals },
                { key: "reminders", label: ui.reminders },
              ].map((item) => `
                <label class="flex items-center justify-between gap-4 rounded-[1.15rem] border border-outline-variant/20 bg-white/78 px-4 py-4 dark:bg-slate-950/48">
                  <span class="text-sm font-semibold text-on-surface">${item.label}</span>
                  <input type="checkbox" data-settings-notification="${item.key}" class="h-4 w-4 rounded border-outline-variant text-primary focus:ring-primary/20" ${preferences.notifications[item.key] ? "checked" : ""} />
                </label>
              `).join("")}
            </div>
          </div>
        </div>
      `;
    }

    let aiUi = {};
    let providerOptions = [];
    let providerSelectOptions = [];
    let noProviderOption = { value: "", label: "", hint: "", disabled: true };
    let noModelOption = { value: "", label: "", hint: "", provider: "", disabled: true };
    let hasAvailableAiModels = false;
    let configuredProviderValue = "";
    let aiProviderValue = "";
    let getAiModelsForProvider = () => [];
    const aiProviderConfigs = aiPreprocessSettings?.provider_configs && typeof aiPreprocessSettings.provider_configs === "object"
      ? aiPreprocessSettings.provider_configs
      : {};
    const getStoredAiProviderConfig = (provider) => aiProviderConfigs[String(provider || "").trim().toLowerCase()] || null;

    if (adminPanel) {
      const accessSection = `
        <section class="rounded-[1.6rem] border border-outline-variant/20 bg-white/72 p-5 dark:bg-slate-950/55">
          <div class="flex flex-wrap items-start justify-between gap-4">
            <div>
              <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.accessTitle}</p>
              <p class="mt-2 text-sm leading-6 text-on-surface-variant">${ui.accessHint}</p>
            </div>
            <span class="rounded-full border border-outline-variant/20 bg-surface-container px-3 py-1.5 text-xs text-on-surface-variant">${ui.accountCount}: ${visibleAccounts.length}</span>
          </div>
          <div class="mt-5 grid gap-4 2xl:grid-cols-[0.7fr,1.3fr]">
            <div class="space-y-3">
              ${renderMetricCard(ui.accountCount, visibleAccounts.length, "accent")}
              <div class="rounded-[1.3rem] border border-outline-variant/20 bg-surface-container-low p-4">
                <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-on-surface-variant">${ui.readOnlyScope}</p>
                <p class="mt-2 text-base font-semibold text-on-surface">${currentScopeLabel}</p>
              </div>
            </div>
            <div class="stitch-settings-account-grid grid gap-3">
              ${visibleAccounts.length
                ? visibleAccounts.map((account) => `
                  <article class="stitch-settings-account-card rounded-[1.2rem] border border-outline-variant/20 bg-surface-container-low p-4">
                    <div class="stitch-settings-account-card-header flex items-start justify-between gap-3">
                      <div class="min-w-0 flex-1">
                        <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${escapeHtml(account.source_platform || "")}</p>
                        <h4 class="stitch-settings-account-title mt-1.5 text-base font-bold text-on-surface" title="${escapeHtml(account.name || "")}">${escapeHtml(account.name || "")}</h4>
                      </div>
                      <span class="shrink-0 rounded-full border border-outline-variant/20 bg-white/85 px-3 py-1.5 text-xs text-on-surface-variant dark:bg-slate-950/45">${ui.syncInterval}: ${account.sync_interval_minutes || 0} min</span>
                    </div>
                    <div class="mt-3 grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto]">
                      <div class="min-w-0 rounded-[0.95rem] bg-white/80 px-3 py-2.5 dark:bg-slate-950/45">
                        <p class="text-[11px] uppercase tracking-[0.22em] text-on-surface-variant">${ui.importDir}</p>
                        <div class="mt-2">${renderImportDirectoryButton(account.import_dir)}</div>
                      </div>
                      <div class="rounded-[0.95rem] bg-white/80 px-3 py-2.5 dark:bg-slate-950/45">
                        <p class="text-[11px] uppercase tracking-[0.22em] text-on-surface-variant">${ui.statusColumn}</p>
                        <p class="mt-1.5 text-sm text-on-surface">${account.is_active ? ui.statusActive : ui.statusInactive}</p>
                      </div>
                    </div>
                  </article>
                `).join("")
                : `<div class="rounded-[1.4rem] border border-dashed border-outline-variant/30 bg-surface-container-low px-5 py-9 text-sm text-on-surface-variant">${ui.noAccounts}</div>`}
            </div>
          </div>
        </section>
      `;
      const accountSection = canManagePlatformAccounts
        ? `
          <section class="rounded-[1.6rem] border border-outline-variant/20 bg-white/72 p-5 dark:bg-slate-950/55">
            <div class="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.addPlatformAccount}</p>
                <p class="mt-2 text-sm leading-6 text-on-surface-variant">${ui.addPlatformAccountHint}</p>
              </div>
              <span class="rounded-full border border-outline-variant/20 bg-surface-container px-3 py-1.5 text-xs text-on-surface-variant">${ui.connectedAccounts}: ${accounts.length}</span>
            </div>
            <div class="mt-5 grid gap-3 md:grid-cols-2">
              ${renderMetricCard(ui.accountCount, visibleAccounts.length, "accent")}
              <div class="rounded-[1.3rem] border border-outline-variant/20 bg-surface-container-low p-4">
                <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-on-surface-variant">${ui.readOnlyScope}</p>
                <p class="mt-2 text-base font-semibold text-on-surface">${currentScopeLabel}</p>
              </div>
            </div>
            <form id="platform-account-form" class="mt-5 space-y-4">
              <input type="hidden" name="account_id" value="${editingAccount?.id || ""}" />
              <div class="grid gap-4 md:grid-cols-2">
                <div class="space-y-2 md:col-span-2">
                  <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.addPlatformAccount}</label>
                  <input name="name" value="${escapeHtml(editingAccount?.name || "")}" placeholder="${ui.accountNamePlaceholder}" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20" />
                </div>
                <div class="space-y-2">
                  <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${translate("dashboard.accountFilter")}</label>
                  <select name="source_platform" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20">
                    ${["KKday", "Klook", "Rezio"].map((platform) => `<option value="${platform}" ${editingAccount?.source_platform === platform ? "selected" : ""}>${platform}</option>`).join("")}
                  </select>
                </div>
                <div class="space-y-2">
                  <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.syncInterval}</label>
                  <input name="sync_interval_minutes" type="number" min="15" value="${editingAccount?.sync_interval_minutes || 240}" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20" />
                </div>
                <div class="space-y-2 md:col-span-2">
                  <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.importDir}</label>
                  <input name="import_dir" value="${escapeHtml(editingAccount?.import_dir || "")}" placeholder="${ui.importDirPlaceholder}" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20" />
                </div>
              </div>
              <div class="flex flex-wrap items-center gap-3">
                <button class="rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-on-primary transition-opacity hover:opacity-90">${editingAccount ? ui.updatePlatformConfig : ui.savePlatformConfig}</button>
                ${editingAccount ? `<button type="button" id="platform-account-cancel" class="rounded-full border border-outline-variant/20 px-5 py-2.5 text-sm font-semibold text-on-surface hover:bg-surface-container">${ui.cancelEdit}</button>` : ""}
                <span class="text-xs text-on-surface-variant">${ui.dangerHint}</span>
              </div>
            </form>
            <div class="stitch-settings-account-grid mt-5 grid gap-3">
              ${accounts.length
                ? accounts.map((account) => `
                  <div class="stitch-settings-account-card rounded-[1.2rem] border border-outline-variant/20 bg-surface-container-low px-4 py-4">
                    <div class="stitch-settings-account-card-header flex items-start justify-between gap-4">
                      <p class="stitch-settings-account-title min-w-0 flex-1 text-sm font-semibold text-on-surface" title="${escapeHtml(`${account.source_platform || ""} / ${account.name || ""}`)}">${escapeHtml(account.source_platform || "")} / ${escapeHtml(account.name || "")}</p>
                      <span class="shrink-0 rounded-full border border-outline-variant/20 bg-white/85 px-3 py-1 text-xs text-on-surface-variant dark:bg-slate-950/45">${account.sync_interval_minutes || 0} min</span>
                    </div>
                    <div class="mt-3 grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto]">
                      <div>${renderImportDirectoryButton(account.import_dir)}</div>
                      <span class="inline-flex items-center justify-center rounded-full border border-outline-variant/20 bg-white/85 px-3 py-1.5 text-xs text-on-surface-variant dark:bg-slate-950/45">${account.is_active ? ui.statusActive : ui.statusInactive}</span>
                    </div>
                    <div class="mt-3 flex flex-wrap items-center gap-2">
                      <button type="button" data-account-edit="${account.id}" class="rounded-full border border-outline-variant/20 px-3 py-1.5 text-xs font-semibold text-on-surface hover:bg-surface-container">${ui.editLabel}</button>
                      <button type="button" data-account-delete="${account.id}" class="rounded-full border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-50 dark:border-red-500/30 dark:hover:bg-red-500/10">${ui.deleteAccount}</button>
                    </div>
                  </div>
                `).join("")
                : `<div class="rounded-[1.2rem] border border-dashed border-outline-variant/30 bg-surface-container-low px-4 py-6 text-sm text-on-surface-variant">${ui.noAccounts}</div>`}
            </div>
          </section>
        `
        : "";

      const userSection = canManageUsers
        ? `
          <section class="rounded-[1.6rem] border border-outline-variant/20 bg-white/72 p-5 dark:bg-slate-950/55">
            <div>
              <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.userAccessTitle}</p>
              <p class="mt-2 text-sm leading-6 text-on-surface-variant">${ui.userAccessHint}</p>
            </div>
            <form id="user-access-form" class="mt-5 space-y-4">
              <input type="hidden" name="user_id" value="${editingUser?.id || ""}" />
              <section class="rounded-[1.25rem] border border-outline-variant/20 bg-surface-container-low p-4">
                <div class="mb-4">
                  <p class="text-[11px] font-semibold uppercase tracking-[0.22em] text-primary/70">${ui.userIdentityTitle}</p>
                  <p class="mt-2 text-sm leading-6 text-on-surface-variant">${ui.userIdentityHint}</p>
                </div>
                <div class="grid gap-4 md:grid-cols-2">
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.userUsername}</label>
                    <input name="username" value="${escapeHtml(editingUser?.username || "")}" ${editingUser ? "disabled" : ""} class="w-full rounded-[1rem] border border-outline-variant/20 bg-white/86 px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20 dark:bg-slate-950/45" />
                  </div>
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.userFullName}</label>
                    <input name="full_name" value="${escapeHtml(editingUser?.full_name || "")}" class="w-full rounded-[1rem] border border-outline-variant/20 bg-white/86 px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20 dark:bg-slate-950/45" />
                  </div>
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.userRole}</label>
                    <select name="role" class="w-full rounded-[1rem] border border-outline-variant/20 bg-white/86 px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20 dark:bg-slate-950/45">
                      ${roleOptions.map((option) => `<option value="${option.value}" ${editingUser?.role === option.value ? "selected" : ""}>${option.label}</option>`).join("")}
                    </select>
                  </div>
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.userPassword}</label>
                    <input name="password" type="password" placeholder="${editingUser ? ui.userPasswordEditHint : ""}" class="w-full rounded-[1rem] border border-outline-variant/20 bg-white/86 px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20 dark:bg-slate-950/45" />
                  </div>
                </div>
                <label class="mt-4 flex items-center gap-3 rounded-[1rem] border border-outline-variant/20 bg-white/86 px-4 py-3 text-sm text-on-surface dark:bg-slate-950/45">
                  <input name="is_active" type="checkbox" class="h-4 w-4 rounded border-outline-variant text-primary focus:ring-primary/20" ${(editingUser?.is_active ?? true) ? "checked" : ""} />
                  <span>${ui.userActive}</span>
                </label>
              </section>
              <section class="rounded-[1.25rem] border border-outline-variant/20 bg-surface-container-low p-4">
                <div class="mb-4">
                  <p class="text-[11px] font-semibold uppercase tracking-[0.22em] text-primary/70">${ui.userAuthorizationTitle}</p>
                  <p class="mt-2 text-sm leading-6 text-on-surface-variant">${ui.userAuthorizationHint}</p>
                </div>
                <div class="flex flex-wrap items-center justify-between gap-3">
                  <p class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${ui.userAssignments}</p>
                  <p class="text-xs text-on-surface-variant">${ui.userAssignmentsHint}</p>
                </div>
                ${accounts.length
                  ? `<div class="mt-3 grid gap-2 sm:grid-cols-2">${accounts.map((account) => `
                      <label class="flex items-center gap-3 rounded-[1rem] bg-white/85 px-3 py-3 text-sm text-on-surface dark:bg-slate-950/45">
                        <input name="assigned_platform_account_ids" type="checkbox" value="${account.id}" class="h-4 w-4 rounded border-outline-variant text-primary focus:ring-primary/20" ${(editingUser?.assigned_platform_account_ids || []).includes(account.id) ? "checked" : ""} />
                        <span>${escapeHtml(account.source_platform || "")} / ${escapeHtml(account.name || "")}</span>
                      </label>
                    `).join("")}</div>`
                  : `<div class="mt-3 text-sm text-on-surface-variant">${ui.noAccounts}</div>`}
              </section>
              <div class="flex flex-wrap items-center gap-3">
                <button class="rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-on-primary transition-opacity hover:opacity-90">${editingUser ? ui.updateUser : ui.createUser}</button>
                ${editingUser ? `<button type="button" id="user-access-cancel" class="rounded-full border border-outline-variant/20 px-5 py-2.5 text-sm font-semibold text-on-surface hover:bg-surface-container">${ui.cancelEdit}</button>` : ""}
              </div>
            </form>
            <div class="mt-5 grid gap-3">
              ${users.length
                ? users.map((user) => `
                  <div class="flex flex-wrap items-center justify-between gap-4 rounded-[1.2rem] border border-outline-variant/20 bg-surface-container-low px-4 py-4">
                    <div>
                      <p class="text-sm font-semibold text-on-surface">${escapeHtml(user.full_name || user.username || "")}</p>
                      <p class="mt-1 text-xs text-on-surface-variant">${escapeHtml(user.username || "")} · ${getRoleLabel(user.role)} · ${user.is_active ? ui.statusActive : ui.statusInactive}</p>
                      <p class="mt-1 text-xs text-on-surface-variant">${user.role === "vendor" ? ui.assignedAccounts.replace("{count}", String((user.assigned_platform_account_ids || []).length)) : ui.allAccounts}</p>
                    </div>
                    <button type="button" data-user-edit="${user.id}" class="rounded-full border border-outline-variant/20 px-3 py-1.5 text-xs font-semibold text-on-surface hover:bg-surface-container">${ui.editLabel}</button>
                  </div>
                `).join("")
                : `<div class="rounded-[1.2rem] border border-dashed border-outline-variant/30 bg-surface-container-low px-4 py-6 text-sm text-on-surface-variant">${ui.noUsers}</div>`}
            </div>
          </section>
        `
        : "";

      aiUi = currentLanguage === "en"
        ? {
          configTitle: "AI Configuration",
          configHint: "Tune model parameters and enable advanced processing for operational workflows.",
          orderTitle: "Enable AI order processing",
          orderHint: "Extract order details from imported files and keep inventory status connected.",
          emailTitle: "Enable AI email parsing",
          emailHint: "Analyze inbound platform emails and route structured changes to the business flow.",
          restoreDefaults: "Restore defaults",
          keyHint: "API keys are stored with the system AI configuration.",
          showApiKey: "Show API key",
          hideApiKey: "Hide API key",
          baseUrlOptional: "Base URL (optional)",
          secondsUnit: "sec",
          noProviders: "No model providers available",
          noProvidersHint: "Add enabled models through the API first.",
          noModels: "No available models",
          noModelsHint: "This provider has no enabled models.",
          saveUnavailable: "Add available AI models through the API before saving.",
        }
        : currentLanguage === "zh-Hant"
          ? {
            configTitle: "AI 配置",
            configHint: "調整模型參數並啟用進階處理能力，優化您的系統行為。",
            orderTitle: "啟用 AI 訂單處理",
            orderHint: "自動從匯入檔案中提取訂單資訊，實現訂單與庫存狀態即時關聯。",
            emailTitle: "啟用 AI 郵件解析",
            emailHint: "深度分析入站郵件內容，智慧識別用戶意圖並自動分類歸檔。",
            restoreDefaults: "恢復預設值",
            keyHint: "您的 API 金鑰會儲存在系統 AI 配置中。",
            showApiKey: "顯示 API Key",
            hideApiKey: "隱藏 API Key",
            baseUrlOptional: "Base URL（可選）",
            secondsUnit: "秒",
            noProviders: "目前無可用模型提供商",
            noProvidersHint: "請先通過 API 維護並啟用模型。",
            noModels: "目前無可用模型",
            noModelsHint: "該提供商沒有已啟用模型。",
            saveUnavailable: "請先通過 API 維護可用 AI 模型後再保存。",
          }
          : {
            configTitle: "AI 配置",
            configHint: "通过调整底层语言模型参数并启用高级处理功能，优化您的系统行为。",
            orderTitle: "启用 AI 订单处理",
            orderHint: "自动从导入文件中提取订单信息，实现订单与库存状态实时关联。",
            emailTitle: "启用 AI 邮件解析",
            emailHint: "深度分析入站邮件内容，智能识别用户意图并自动分类归档。",
            restoreDefaults: "恢复默认值",
            keyHint: "您的 API 密钥会储存在系统 AI 配置中。",
            showApiKey: "显示 API Key",
            hideApiKey: "隐藏 API Key",
            baseUrlOptional: "Base URL（可选）",
            secondsUnit: "秒",
            noProviders: "当前无可用模型提供商",
            noProvidersHint: "请先通过 API 维护并启用模型。",
            noModels: "当前无可用模型",
            noModelsHint: "该提供商没有已启用模型。",
            saveUnavailable: "请先通过 API 维护可用 AI 模型后再保存。",
          };
      const aiProviderOptions = [
        {
          value: "openai",
          label: "OpenAI",
          hint: "GPT / reasoning",
          baseUrl: "https://api.openai.com/v1",
          iconSrc: "/stitch/assets/ai-providers/openai.svg",
          icon: '<svg viewBox="0 0 24 24" aria-hidden="true" class="h-4 w-4"><path fill="currentColor" d="M12 2.2c1.86 0 3.51.95 4.48 2.4 1.66.06 3.2.96 4.06 2.4.93 1.62.85 3.55-.02 5.05.77 1.45.74 3.24-.13 4.72-.92 1.59-2.61 2.45-4.32 2.48A5.37 5.37 0 0 1 11.61 22a5.34 5.34 0 0 1-4.48-2.4 5.31 5.31 0 0 1-4.06-2.4 5.38 5.38 0 0 1 .02-5.05 5.31 5.31 0 0 1 .13-4.72 5.35 5.35 0 0 1 4.32-2.48A5.37 5.37 0 0 1 12 2.2Zm0 1.62c-1.16 0-2.24.55-2.92 1.47l4.52 2.61a.81.81 0 0 1 .41.7v5.23l1.78-1.03V8.57a3.72 3.72 0 0 0-3.79-4.75ZM6.67 6.63c-.87.11-1.67.62-2.13 1.42a3.72 3.72 0 0 0-.07 3.74L9 9.17a.81.81 0 0 1 .81 0l4.53 2.62V9.72L10.7 7.62a3.68 3.68 0 0 0-4.03-.99Zm10.69-.35v5.23c0 .29-.15.56-.41.7l-4.52 2.62 1.78 1.03 3.64-2.1a3.72 3.72 0 0 0-.49-7.48ZM4.05 13.63a3.72 3.72 0 0 0 .42 2.76 3.7 3.7 0 0 0 3.22 1.86v-5.23c0-.29.15-.56.41-.7l4.52-2.62-1.78-1.03-3.64 2.1a3.68 3.68 0 0 0-3.15 2.9Zm11.85-.23-4.52 2.61a.81.81 0 0 1-.81 0L6.04 13.4v2.06l3.64 2.1a3.72 3.72 0 0 0 6.22-4.16Zm3.63-1.19L15 14.83a.81.81 0 0 1-.81 0L9.66 12.2v2.06l3.64 2.1a3.72 3.72 0 0 0 5.8-1.27 3.7 3.7 0 0 0 .43-2.88Z"/></svg>',
        },
        {
          value: "gemini",
          label: "Gemini",
          hint: "Google AI",
          baseUrl: "https://generativelanguage.googleapis.com/v1beta/openai/",
          iconSrc: "/stitch/assets/ai-providers/gemini.svg",
          icon: '<span class="text-[11px] font-black">G</span>',
        },
        {
          value: "deepseek",
          label: "DeepSeek",
          hint: "DeepSeek API",
          baseUrl: "https://api.deepseek.com",
          iconSrc: "/stitch/assets/ai-providers/deepseek.svg",
          icon: '<span class="text-[11px] font-black">DS</span>',
        },
        {
          value: "glm",
          label: "GLM",
          hint: "Z.ai / BigModel",
          baseUrl: "https://open.bigmodel.cn/api/paas/v4",
          iconSrc: "/stitch/assets/ai-providers/glm.svg",
          icon: '<span class="text-[11px] font-black">GL</span>',
        },
        {
          value: "minimax",
          label: "MiniMax",
          hint: "MiniMax API",
          baseUrl: "https://api.minimax.io/v1",
          iconSrc: "/stitch/assets/ai-providers/minimax.svg",
          icon: '<span class="text-[11px] font-black">MM</span>',
        },
        {
          value: "qwen",
          label: "Qwen",
          hint: "DashScope compatible",
          baseUrl: "https://dashscope.aliyuncs.com/compatible-mode/v1",
          iconSrc: "/stitch/assets/ai-providers/qwen.svg",
          icon: '<span class="text-[11px] font-black">QW</span>',
        },
      ];
      const aiModelRecords = aiModelOptionsFromApi
        .map((item) => ({
          id: item.id,
          value: String(item.model_id || "").trim(),
          label: String(item.display_name || item.model_id || "").trim(),
          provider: String(item.provider || "").trim().toLowerCase(),
          hint: item.description || item.model_id,
          is_enabled: item.is_enabled !== false,
          sort_order: Number(item.sort_order ?? 100),
        }))
        .filter((option) => option.provider && option.value && option.is_enabled)
        .sort((left, right) => left.provider.localeCompare(right.provider) || left.sort_order - right.sort_order || left.label.localeCompare(right.label));
      const getProviderMeta = (provider) => aiProviderOptions.find((option) => option.value === provider);
      const aiProviderValues = [...new Set(aiModelRecords.map((option) => option.provider))];
      providerOptions = aiProviderValues.map((provider) => {
        const meta = getProviderMeta(provider);
        return {
          value: provider,
          label: meta?.label || provider,
          hint: meta?.hint || "API managed provider",
          baseUrl: meta?.baseUrl || "",
          iconSrc: meta?.iconSrc,
          icon: meta?.icon || '<span class="text-[11px] font-black">AI</span>',
        };
      });
      noProviderOption = { value: "", label: aiUi.noProviders, hint: aiUi.noProvidersHint, disabled: true, icon: '<span class="text-[11px] font-black">AI</span>' };
      noModelOption = { value: "", label: aiUi.noModels, hint: aiUi.noModelsHint, provider: "", disabled: true };
      hasAvailableAiModels = providerOptions.length > 0 && aiModelRecords.length > 0;
      configuredProviderValue = String(aiPreprocessSettings?.provider || "").trim().toLowerCase();
      const configuredModelValue = String(aiPreprocessSettings?.model || "").trim();
      aiProviderValue = hasAvailableAiModels
        ? (providerOptions.some((option) => option.value === configuredProviderValue) ? configuredProviderValue : providerOptions[0].value)
        : "";
      getAiModelsForProvider = (provider) => aiModelRecords.filter((option) => option.provider === provider);
      const currentProviderModelOptions = aiProviderValue ? getAiModelsForProvider(aiProviderValue) : [];
      const aiModelValue = currentProviderModelOptions.some((option) => option.value === configuredModelValue)
        ? configuredModelValue
        : (currentProviderModelOptions[0]?.value || "");
      providerSelectOptions = hasAvailableAiModels ? providerOptions : [noProviderOption];
      const modelOptions = currentProviderModelOptions.length ? currentProviderModelOptions : [noModelOption];
      const selectedProviderConfig = getStoredAiProviderConfig(aiProviderValue);
      const rawAiTimeoutValue = Number(aiPreprocessSettings?.timeout_seconds || 300);
      const rawProviderTimeoutValue = Number(selectedProviderConfig?.timeout_seconds || rawAiTimeoutValue || 300);
      const aiTimeoutValue = Number.isFinite(rawProviderTimeoutValue) && rawProviderTimeoutValue > 0
        ? rawProviderTimeoutValue
        : 300;
      const aiOrderEnabled = Boolean(aiPreprocessSettings?.order_enabled ?? aiPreprocessSettings?.enabled);
      const aiEmailEnabled = Boolean(aiPreprocessSettings?.email_enabled ?? aiPreprocessSettings?.enabled);
      const renderAiBrandImage = (option, kind) => {
        const brand = kind === "provider"
          ? option
          : providerOptions.find((provider) => provider.value === option.provider) || providerOptions.find((provider) => provider.value === aiProviderValue) || providerOptions[0];
        const label = escapeHtml(brand?.label || option.label || "AI");
        if (brand?.iconSrc) {
          return `<img src="${escapeHtml(brand.iconSrc)}" alt="${label}" class="h-6 w-6 object-contain" loading="lazy" />`;
        }
        return brand?.icon || '<span class="text-[11px] font-black">AI</span>';
      };
      const renderAiSelectedContent = (option, kind) => `
        <span class="flex min-w-0 items-center gap-3">
          <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-outline-variant/20 bg-white text-on-surface shadow-[0_1px_0_rgba(15,23,42,0.04)]">${renderAiBrandImage(option, kind)}</span>
          <span class="min-w-0">
            <span class="block truncate text-sm font-semibold text-on-surface">${escapeHtml(option.label)}</span>
            <span class="block truncate text-[11px] text-on-surface-variant">${escapeHtml(option.hint || "")}</span>
          </span>
        </span>
      `;
      const renderAiOptionButton = (option, kind, selectedValue) => {
        const isSelected = option.value === selectedValue;
        const disabledAttr = option.disabled ? "disabled aria-disabled=\"true\"" : "";
        const stateClass = option.disabled
          ? "cursor-not-allowed opacity-70"
          : (isSelected ? "bg-surface-container-high ring-1 ring-outline-variant/25" : "hover:bg-surface-container");
        return `
          <button type="button" ${disabledAttr} data-ai-select-option="${kind}" data-value="${escapeHtml(option.value)}" class="flex w-full items-center justify-between gap-3 rounded-[0.85rem] px-3 py-2.5 text-left transition ${stateClass}">
            ${renderAiSelectedContent(option, kind)}
            ${isSelected ? '<svg viewBox="0 0 20 20" aria-hidden="true" class="h-4 w-4 shrink-0 text-on-surface-variant"><path fill="currentColor" d="m7.7 13.3-3-3a1 1 0 0 1 1.4-1.4l2.3 2.29 5.5-5.49a1 1 0 1 1 1.4 1.42l-6.2 6.18a1 1 0 0 1-1.4 0Z"/></svg>' : ""}
          </button>
        `;
      };
      const renderAiSelect = (kind, name, options, selectedValue) => {
        const selected = options.find((option) => option.value === selectedValue) || options[0] || { value: "", label: "", hint: "", disabled: true };
        const disabledAttr = selected.disabled ? "disabled aria-disabled=\"true\"" : "";
        return `
          <div class="relative" data-ai-select="${kind}">
            <input type="hidden" name="${name}" value="${escapeHtml(selected.value)}" data-ai-select-value="${kind}" />
            <button type="button" ${disabledAttr} data-ai-select-trigger="${kind}" class="flex w-full items-center justify-between gap-3 rounded-[1rem] border border-outline-variant/25 bg-white px-4 py-3 text-left shadow-[0_1px_0_rgba(15,23,42,0.04)] transition hover:border-outline focus:outline-none focus:ring-2 focus:ring-outline-variant/25 disabled:cursor-not-allowed disabled:opacity-70 dark:bg-slate-950/55">
              <span data-ai-select-display="${kind}" class="min-w-0">${renderAiSelectedContent(selected, kind)}</span>
              <svg viewBox="0 0 20 20" aria-hidden="true" class="h-5 w-5 shrink-0 text-on-surface-variant"><path fill="currentColor" d="M5.23 7.21a.75.75 0 0 1 1.06.02L10 11.17l3.71-3.94a.75.75 0 1 1 1.08 1.04l-4.25 4.5a.75.75 0 0 1-1.08 0l-4.25-4.5a.75.75 0 0 1 .02-1.06Z"/></svg>
            </button>
            <div data-ai-select-menu="${kind}" class="absolute left-0 right-0 top-[calc(100%+0.4rem)] z-30 hidden overflow-hidden rounded-[1rem] border border-outline-variant/20 bg-white p-1.5 shadow-[0_18px_45px_rgba(15,23,42,0.14)] dark:bg-slate-950">
              ${options.map((option) => renderAiOptionButton(option, kind, selected.value)).join("")}
            </div>
          </div>
        `;
      };
      const aiSection = canManageAi && aiPreprocessSettings
        ? `
          <section class="rounded-[1.6rem] border border-outline-variant/20 bg-white/82 p-5 shadow-[0_18px_45px_rgba(15,23,42,0.06)] dark:bg-slate-950/60">
            <div class="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${aiUi.configTitle}</p>
                <p class="mt-2 text-sm leading-6 text-on-surface-variant">${aiUi.configHint}</p>
              </div>
              <span class="rounded-full border border-outline-variant/20 bg-surface-container px-3 py-1.5 text-xs font-semibold text-on-surface-variant">${escapeHtml(aiModelValue || aiUi.noModels)}</span>
            </div>
            <form id="ai-preprocess-form" class="mt-5 space-y-5">
              <div class="grid gap-3 md:grid-cols-2">
                <label class="group flex min-h-[5.6rem] cursor-pointer items-start justify-between gap-3 rounded-[1rem] border border-outline-variant/20 bg-surface-container-low p-3 transition hover:border-outline-variant/40 hover:bg-surface-container">
                  <span class="flex min-w-0 gap-3">
                    <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-[0.8rem] border border-outline-variant/20 bg-surface-container text-on-surface-variant">
                      <svg viewBox="0 0 24 24" aria-hidden="true" class="h-5 w-5"><path fill="currentColor" d="m12 2 1.52 4.7h4.94l-4 2.9 1.53 4.7L12 11.4l-3.99 2.9 1.53-4.7-4-2.9h4.94L12 2Zm-6.3 13.2.8 2.46h2.58l-2.09 1.52.8 2.46-2.09-1.52-2.09 1.52.8-2.46-2.09-1.52H4.9l.8-2.46Zm12.6 0 .8 2.46h2.58l-2.09 1.52.8 2.46-2.09-1.52-2.09 1.52.8-2.46-2.09-1.52h2.58l.8-2.46Z"/></svg>
                    </span>
                    <span>
                      <span class="block text-sm font-bold text-on-surface">${aiUi.orderTitle}</span>
                      <span class="mt-1.5 block text-[11px] leading-4 text-on-surface-variant">${aiUi.orderHint}</span>
                    </span>
                  </span>
                  <input name="order_enabled" type="checkbox" class="mt-1 h-5 w-5 rounded-full border-outline-variant text-primary focus:ring-primary/20" ${aiOrderEnabled ? "checked" : ""} />
                </label>
                <label class="group flex min-h-[5.6rem] cursor-pointer items-start justify-between gap-3 rounded-[1rem] border border-outline-variant/20 bg-surface-container-low p-3 transition hover:border-outline-variant/40 hover:bg-surface-container">
                  <span class="flex min-w-0 gap-3">
                    <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-[0.8rem] border border-outline-variant/20 bg-surface-container text-on-surface-variant">
                      <svg viewBox="0 0 24 24" aria-hidden="true" class="h-5 w-5"><path fill="currentColor" d="M12 2.5 20 6v5.5c0 5.05-3.41 8.77-8 10-4.59-1.23-8-4.95-8-10V6l8-3.5Zm0 2.18L6 7.3v4.2c0 3.82 2.38 6.65 6 7.91 3.62-1.26 6-4.09 6-7.91V7.3l-6-2.62Zm3.53 5.85-4.22 4.22a.75.75 0 0 1-1.06 0l-1.78-1.78a.75.75 0 1 1 1.06-1.06l1.25 1.25 3.69-3.69a.75.75 0 1 1 1.06 1.06Z"/></svg>
                    </span>
                    <span>
                      <span class="block text-sm font-bold text-on-surface">${aiUi.emailTitle}</span>
                      <span class="mt-1.5 block text-[11px] leading-4 text-on-surface-variant">${aiUi.emailHint}</span>
                    </span>
                  </span>
                  <input name="email_enabled" type="checkbox" class="mt-1 h-5 w-5 rounded-full border-outline-variant text-primary focus:ring-primary/20" ${aiEmailEnabled ? "checked" : ""} />
                </label>
              </div>
              <div class="rounded-[1.2rem] border border-outline-variant/20 bg-white/78 p-4 dark:bg-slate-950/45">
                <p class="text-sm font-bold text-on-surface">${aiUi.configTitle}</p>
                <div class="mt-5 grid gap-4 md:grid-cols-2">
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${translate("settingsPage.aiPreprocessProvider")}</label>
                    ${renderAiSelect("provider", "provider", providerSelectOptions, aiProviderValue)}
                  </div>
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${translate("settingsPage.aiPreprocessModel")}</label>
                    ${renderAiSelect("model", "model", modelOptions, aiModelValue)}
                  </div>
                  <div class="space-y-2 md:col-span-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${translate("settingsPage.aiPreprocessApiKey")}</label>
                    <div class="relative">
                      <input name="api_key" type="password" value="${escapeHtml(selectedProviderConfig?.api_key ?? aiPreprocessSettings.api_key ?? "")}" placeholder="${translate("settingsPage.aiPreprocessApiKeyPlaceholder")}" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 pr-12 text-sm text-on-surface focus:ring-2 focus:ring-primary/20" />
                      <button type="button" data-ai-api-key-toggle data-visible="false" class="absolute right-3 top-1/2 -translate-y-1/2 rounded-full p-2 text-on-surface-variant transition hover:bg-surface-container hover:text-on-surface" aria-label="${escapeHtml(aiUi.showApiKey)}" title="${escapeHtml(aiUi.showApiKey)}">
                        ${aiApiKeyVisibleIcon}
                      </button>
                    </div>
                    <p class="text-xs leading-5 text-on-surface-variant">${aiUi.keyHint}</p>
                  </div>
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${aiUi.baseUrlOptional}</label>
                    <input name="base_url" value="${escapeHtml(selectedProviderConfig?.base_url ?? aiPreprocessSettings.base_url ?? "")}" placeholder="${escapeHtml(providerOptions.find((option) => option.value === aiProviderValue)?.baseUrl || "")}" class="w-full rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm text-on-surface focus:ring-2 focus:ring-primary/20" />
                  </div>
                  <div class="space-y-2">
                    <label class="text-[11px] font-semibold uppercase tracking-[0.22em] text-on-surface-variant">${translate("settingsPage.aiPreprocessTimeout")}</label>
                    <div class="flex overflow-hidden rounded-[1rem] border border-outline-variant/20 bg-surface-container-low focus-within:ring-2 focus-within:ring-primary/20">
                      <input name="timeout_seconds" type="number" min="10" max="600" value="${aiTimeoutValue}" class="min-w-0 flex-1 border-none bg-transparent px-4 py-3 text-sm text-on-surface focus:ring-0" />
                      <span class="flex items-center border-l border-outline-variant/20 bg-surface-container px-4 text-xs font-semibold text-on-surface-variant">${aiUi.secondsUnit}</span>
                    </div>
                  </div>
                </div>
                <div class="mt-5 flex flex-wrap items-center justify-end gap-3 border-t border-outline-variant/20 pt-5">
                  <button type="button" id="ai-preprocess-reset" class="rounded-full border border-outline-variant/25 bg-white px-5 py-2.5 text-sm font-semibold text-on-surface transition hover:bg-surface-container dark:bg-slate-950/55">${aiUi.restoreDefaults}</button>
                  <button ${hasAvailableAiModels ? "" : "disabled"} class="rounded-full bg-primary px-6 py-2.5 text-sm font-semibold text-on-primary shadow-[0_12px_28px_rgba(0,68,132,0.18)] transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50">${translate("settingsPage.aiPreprocessSave")}</button>
                </div>
              </div>
            </form>
          </section>
        `
        : "";

      adminPanel.innerHTML = `
        ${renderSectionHeader(ui.navAdmin, ui.adminTitle, ui.adminHint)}
        <div class="mt-7 grid gap-5 2xl:grid-cols-[1.08fr,0.92fr]">
          <div class="space-y-5">
            ${canManagePlatformAccounts ? accountSection : accessSection}
          </div>
          <div class="space-y-5">
            ${canManageUsers ? userSection : ""}
            ${canManageAi ? aiSection : ""}
            ${!canManagePlatformAccounts && !canManageUsers && !canManageAi
              ? `<div class="rounded-[1.5rem] border border-dashed border-outline-variant/30 bg-white/68 px-5 py-9 text-sm text-on-surface-variant dark:bg-slate-950/45">${ui.noAdminAccess}</div>`
              : ""}
          </div>
        </div>
      `;
    }

    if (securityPanel) {
      securityPanel.innerHTML = `
        ${renderSectionHeader(ui.navSecurity, ui.securityTitle, ui.securityHint)}
        <div class="mt-6 space-y-4">
          <div class="rounded-[1.5rem] border border-primary/15 bg-[linear-gradient(180deg,rgba(255,255,255,0.90),rgba(241,246,255,0.95))] p-5 dark:bg-[linear-gradient(180deg,rgba(17,26,40,0.94),rgba(10,16,27,0.98))]">
            <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.passwordCardTitle}</p>
            <p class="mt-3 text-sm leading-6 text-on-surface-variant">${ui.passwordCardHint}</p>
            <button type="button" id="settings-change-password" class="mt-5 w-full rounded-full bg-primary px-5 py-3 text-sm font-semibold text-on-primary transition-opacity hover:opacity-90">${ui.changePassword}</button>
          </div>
          <div class="rounded-[1.5rem] border border-outline-variant/20 bg-white/72 p-5 dark:bg-slate-950/55">
            <div class="flex flex-wrap items-start justify-between gap-3">
              <div>
                <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">${ui.sessionTitle}</p>
                <p class="mt-2 text-sm leading-6 text-on-surface-variant">${ui.sessionHint}</p>
              </div>
              <span class="rounded-full border border-outline-variant/20 bg-surface-container px-3 py-1.5 text-xs text-on-surface-variant">${activeSessions.length}</span>
            </div>
            <div class="mt-4 grid gap-3">
              ${activeSessions.length
                ? activeSessions.map((session) => `
                  <div class="rounded-[1.15rem] border border-outline-variant/20 bg-surface-container-low px-4 py-4">
                    <div class="flex flex-wrap items-start justify-between gap-3">
                      <div class="min-w-0">
                        <p class="text-sm font-semibold text-on-surface">${escapeHtml(session.device_label || ui.notAvailable)}</p>
                        <p class="mt-1 text-xs text-on-surface-variant">${session.is_current ? ui.sessionCurrent : ui.sessionOther} · ${ui.sessionIp}: ${escapeHtml(session.ip_address || ui.notAvailable)}</p>
                      </div>
                      ${session.is_current
                        ? `<span class="rounded-full bg-primary/10 px-3 py-1.5 text-xs font-semibold text-primary">${ui.sessionCurrent}</span>`
                        : `<button type="button" data-session-revoke="${session.id}" class="rounded-full border border-outline-variant/20 px-3 py-1.5 text-xs font-semibold text-on-surface hover:bg-surface-container">${ui.sessionRevoke}</button>`}
                    </div>
                    <div class="mt-3 grid gap-2 text-xs text-on-surface-variant sm:grid-cols-3">
                      <span>${ui.sessionStarted}: ${formatDateTime(session.created_at)}</span>
                      <span>${ui.sessionLastUsed}: ${formatDateTime(session.last_used_at)}</span>
                      <span>${ui.sessionExpires}: ${formatDateTime(session.expires_at)}</span>
                    </div>
                  </div>
                `).join("")
                : `<div class="rounded-[1.15rem] border border-dashed border-outline-variant/30 bg-surface-container-low px-4 py-6 text-sm text-on-surface-variant">${ui.sessionNone}</div>`}
            </div>
          </div>
        </div>
      `;
    }

    if (helperPanel) {
      helperPanel.innerHTML = `
        <div class="flex flex-col gap-4 2xl:flex-row 2xl:items-center 2xl:justify-between">
          <div class="min-w-0">
            <p class="text-[11px] font-semibold uppercase tracking-[0.24em] text-primary/70">Assist</p>
            <h3 class="mt-2 text-xl font-extrabold tracking-[-0.02em] text-on-surface">${ui.helperTitle}</h3>
            <p class="mt-2 max-w-2xl text-sm leading-6 text-on-surface-variant">${ui.helperHint}</p>
          </div>
          <nav class="stitch-settings-helper-nav" aria-label="${escapeHtml(ui.helperTitle)}">
            ${[
              { href: "#settings-overview-panel", label: ui.navOverview, caption: ui.profileTitle },
              { href: "#settings-admin-panel", label: ui.navAdmin, caption: ui.adminTitle },
              { href: "#settings-security-panel", label: ui.navSecurity, caption: ui.securityTitle },
            ].map((item) => `
              <a href="${item.href}" class="stitch-settings-helper-link">
                <span class="stitch-settings-helper-link-label">${item.label}</span>
                <span class="stitch-settings-helper-link-caption">${item.caption}</span>
              </a>
            `).join("")}
          </nav>
        </div>
        <div class="mt-4 rounded-[1rem] border border-outline-variant/20 bg-surface-container-low px-4 py-3 text-sm leading-6 text-on-surface-variant dark:bg-slate-950/45">
          <span class="font-semibold text-primary">${ui.operationalWarningTitle}</span>
          <span class="ml-2">${ui.operationalWarningBody}</span>
        </div>
      `;
    }

    if (searchInput && !searchInput.dataset.bound) {
      searchInput.dataset.bound = "true";
      searchInput.addEventListener("input", (event) => {
        const keyword = String(event.target.value || "").trim().toLowerCase();
        sectionConfig.forEach(({ element, title }) => {
          if (!element) return;
          const haystack = `${title} ${element.textContent || ""}`.toLowerCase();
          element.hidden = keyword ? !haystack.includes(keyword) : false;
        });
      });
    }

    const languageSelect = document.getElementById("settings-language-select");
    if (languageSelect) {
      languageSelect.addEventListener("change", async (event) => {
        currentLanguage = String(event.target.value || "zh-Hans");
        localStorage.setItem(LANGUAGE_KEY, currentLanguage);
        document.documentElement.lang = getDocumentLanguageTag();
        await renderCurrentPage();
      });
    }

    const exportFormatSelect = document.getElementById("settings-export-format");
    if (exportFormatSelect) {
      exportFormatSelect.addEventListener("change", (event) => {
        saveSettingsPreferences({
          ...preferences,
          exportFormat: String(event.target.value || "xlsx"),
        });
      });
    }

    qsa("[data-setting-theme]").forEach((button) => {
      button.addEventListener("click", async () => {
        const theme = button.getAttribute("data-setting-theme") || "system";
        saveSettingsPreferences({
          ...preferences,
          theme,
        });
        applyThemePreference(theme);
        await hydrateSettings();
      });
    });

    qsa("[data-settings-notification]").forEach((input) => {
      input.addEventListener("change", (event) => {
        const key = event.target.getAttribute("data-settings-notification");
        if (!key) return;
        saveSettingsPreferences({
          ...preferences,
          notifications: {
            ...preferences.notifications,
            [key]: Boolean(event.target.checked),
          },
        });
      });
    });

    const platformAccountForm = document.getElementById("platform-account-form");
    if (platformAccountForm) {
      platformAccountForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const formData = new FormData(platformAccountForm);
        const accountId = formData.get("account_id") ? Number(formData.get("account_id")) : null;
        const payload = {
          name: String(formData.get("name") || "").trim(),
          source_platform: String(formData.get("source_platform") || "KKday"),
          sync_interval_minutes: Number(formData.get("sync_interval_minutes") || 240),
          import_dir: String(formData.get("import_dir") || "").trim(),
        };
        try {
          if (accountId) {
            await api(`/platform-accounts/${accountId}`, {
              method: "PUT",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload),
            });
          } else {
            await api("/platform-accounts", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload),
            });
          }
          if (adminPanel) {
            delete adminPanel.dataset.editingAccountId;
          }
          await hydrateSettings();
        } catch (error) {
          alert(formatRequestError(error, accountId ? ui.updatePlatformConfig : ui.savePlatformConfig));
        }
      });
    }

    const platformAccountCancel = document.getElementById("platform-account-cancel");
    if (platformAccountCancel) {
      platformAccountCancel.addEventListener("click", async () => {
        if (adminPanel) {
          delete adminPanel.dataset.editingAccountId;
        }
        await hydrateSettings();
      });
    }

    qsa("[data-account-edit]", adminPanel || document).forEach((button) => {
      button.addEventListener("click", async () => {
        if (adminPanel) {
          adminPanel.dataset.editingAccountId = button.getAttribute("data-account-edit") || "";
        }
        await hydrateSettings();
      });
    });

    qsa("[data-account-delete]", adminPanel || document).forEach((button) => {
      button.addEventListener("click", async () => {
        const accountId = button.getAttribute("data-account-delete");
        if (!accountId) return;
        if (!window.confirm(ui.deleteAccountConfirm)) return;
        try {
          await api(`/platform-accounts/${accountId}`, { method: "DELETE" });
          if (adminPanel?.dataset.editingAccountId === accountId) {
            delete adminPanel.dataset.editingAccountId;
          }
          await hydrateSettings();
        } catch (error) {
          alert(formatRequestError(error, ui.deleteAccountConfirm));
        }
      });
    });

    const userAccessForm = document.getElementById("user-access-form");
    if (userAccessForm) {
      userAccessForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const formData = new FormData(userAccessForm);
        const userId = formData.get("user_id") ? Number(formData.get("user_id")) : null;
        const password = String(formData.get("password") || "").trim();
        const userToastContainer = userAccessForm.closest("section") || adminPanel;
        if (!userId && password.length < 8) {
          showSystemToast({
            tone: "danger",
            title: ui.userCreateFailed,
            body: getLocalizedUserManagementMessage("passwordTooShort", ui.missingPassword),
            icon: "error",
            container: userToastContainer,
          });
          return;
        }
        const payload = {
          full_name: String(formData.get("full_name") || "").trim(),
          role: String(formData.get("role") || "vendor"),
          is_active: qs('input[name="is_active"]', userAccessForm)?.checked || false,
          assigned_platform_account_ids: qsa('input[name="assigned_platform_account_ids"]:checked', userAccessForm).map((input) => Number(input.value)),
        };
        if (userId) {
          payload.password = password || null;
        } else {
          payload.username = String(formData.get("username") || "").trim();
          payload.password = password;
        }
        try {
          if (userId) {
            await api(`/users/${userId}`, {
              method: "PUT",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload),
            });
          } else {
            await api("/users", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(payload),
            });
          }
          if (adminPanel) {
            delete adminPanel.dataset.editingUserId;
          }
          await hydrateSettings();
        } catch (error) {
          showUserManagementErrorToast(error, userId ? ui.userUpdateFailed : ui.userCreateFailed, userToastContainer);
        }
      });
    }

    const userAccessCancel = document.getElementById("user-access-cancel");
    if (userAccessCancel) {
      userAccessCancel.addEventListener("click", async () => {
        if (adminPanel) {
          delete adminPanel.dataset.editingUserId;
        }
        await hydrateSettings();
      });
    }

    qsa("[data-user-edit]", adminPanel || document).forEach((button) => {
      button.addEventListener("click", async () => {
        if (adminPanel) {
          adminPanel.dataset.editingUserId = button.getAttribute("data-user-edit") || "";
        }
        await hydrateSettings();
      });
    });

    const aiPreprocessForm = document.getElementById("ai-preprocess-form");
    if (aiPreprocessForm) {
      const closeAiSelectMenus = () => {
        qsa("[data-ai-select-menu]", aiPreprocessForm).forEach((menu) => menu.classList.add("hidden"));
      };
      const renderAiBrandImage = (option, kind) => {
        const selectedProviderValue = qs('[data-ai-select-value="provider"]', aiPreprocessForm)?.value || aiProviderValue;
        const brand = kind === "provider"
          ? option
          : providerOptions.find((provider) => provider.value === option.provider) || providerOptions.find((provider) => provider.value === selectedProviderValue) || providerOptions[0];
        const label = escapeHtml(brand?.label || option.label || "AI");
        if (brand?.iconSrc) {
          return `<img src="${escapeHtml(brand.iconSrc)}" alt="${label}" class="h-6 w-6 object-contain" loading="lazy" />`;
        }
        return '<span class="text-[11px] font-black">AI</span>';
      };
      const renderAiOptionContent = (option, kind) => `
        <span class="flex min-w-0 items-center gap-3">
          <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-outline-variant/20 bg-white text-on-surface shadow-[0_1px_0_rgba(15,23,42,0.04)]">${renderAiBrandImage(option, kind)}</span>
          <span class="min-w-0">
            <span class="block truncate text-sm font-semibold text-on-surface">${escapeHtml(option.label)}</span>
            <span class="block truncate text-[11px] text-on-surface-variant">${escapeHtml(option.hint || "")}</span>
          </span>
        </span>
      `;
      const renderAiOptionButton = (option, kind, selectedValue) => {
        const isSelected = option.value === selectedValue;
        const disabledAttr = option.disabled ? "disabled aria-disabled=\"true\"" : "";
        const stateClass = option.disabled
          ? "cursor-not-allowed opacity-70"
          : (isSelected ? "bg-surface-container-high ring-1 ring-outline-variant/25" : "hover:bg-surface-container");
        return `
          <button type="button" ${disabledAttr} data-ai-select-option="${kind}" data-value="${escapeHtml(option.value)}" class="flex w-full items-center justify-between gap-3 rounded-[0.85rem] px-3 py-2.5 text-left transition ${stateClass}">
            ${renderAiOptionContent(option, kind)}
            ${isSelected ? '<svg viewBox="0 0 20 20" aria-hidden="true" class="h-4 w-4 shrink-0 text-on-surface-variant"><path fill="currentColor" d="m7.7 13.3-3-3a1 1 0 0 1 1.4-1.4l2.3 2.29 5.5-5.49a1 1 0 1 1 1.4 1.42l-6.2 6.18a1 1 0 0 1-1.4 0Z"/></svg>' : ""}
          </button>
        `;
      };
      const getVisibleModelOptions = (providerValue) => {
        const providerModels = getAiModelsForProvider(providerValue);
        return providerModels.length ? providerModels : [noModelOption];
      };
      const updateAiSelect = (kind, option, options) => {
        const root = qs(`[data-ai-select="${kind}"]`, aiPreprocessForm);
        const input = qs(`[data-ai-select-value="${kind}"]`, root || aiPreprocessForm);
        const display = qs(`[data-ai-select-display="${kind}"]`, root || aiPreprocessForm);
        const menu = qs(`[data-ai-select-menu="${kind}"]`, root || aiPreprocessForm);
        if (input) input.value = option.value;
        if (display) display.innerHTML = renderAiOptionContent(option, kind);
        if (menu) menu.innerHTML = options.map((item) => renderAiOptionButton(item, kind, option.value)).join("");
      };
      const applyStoredAiProviderConfig = (providerOption) => {
        const config = getStoredAiProviderConfig(providerOption?.value);
        const apiKeyInput = qs('input[name="api_key"]', aiPreprocessForm);
        const baseUrlInput = qs('input[name="base_url"]', aiPreprocessForm);
        const timeoutInput = qs('input[name="timeout_seconds"]', aiPreprocessForm);
        if (apiKeyInput) apiKeyInput.value = config?.api_key || "";
        if (baseUrlInput) {
          baseUrlInput.value = config?.base_url || "";
          baseUrlInput.placeholder = providerOption?.baseUrl || "";
        }
        if (timeoutInput) timeoutInput.value = String(config?.timeout_seconds || 300);
      };
      qsa("[data-ai-select-trigger]", aiPreprocessForm).forEach((trigger) => {
        trigger.addEventListener("click", () => {
          const kind = trigger.getAttribute("data-ai-select-trigger");
          const menu = qs(`[data-ai-select-menu="${kind}"]`, aiPreprocessForm);
          const wasOpen = menu && !menu.classList.contains("hidden");
          closeAiSelectMenus();
          if (menu && !wasOpen) {
            menu.classList.remove("hidden");
          }
        });
      });
      aiPreprocessForm.addEventListener("click", (event) => {
        const button = event.target.closest("[data-ai-select-option]");
        if (!button || !aiPreprocessForm.contains(button)) return;
        if (button.disabled) return;
        const kind = button.getAttribute("data-ai-select-option") || "";
        const value = button.getAttribute("data-value") || "";
        const selectedProviderValue = qs('[data-ai-select-value="provider"]', aiPreprocessForm)?.value || aiProviderValue;
        const options = kind === "provider" ? providerOptions : getVisibleModelOptions(selectedProviderValue);
        const option = options.find((item) => item.value === value) || options[0];
        if (!option || option.disabled) return;
        updateAiSelect(kind, option, options);
        if (kind === "provider") {
          const baseUrlInput = qs('input[name="base_url"]', aiPreprocessForm);
          const nextModelOptions = getVisibleModelOptions(option.value);
          const nextModel = nextModelOptions[0];
          if (baseUrlInput) baseUrlInput.placeholder = option.baseUrl || "";
          if (nextModel) updateAiSelect("model", nextModel, nextModelOptions);
          applyStoredAiProviderConfig(option);
        }
        closeAiSelectMenus();
      });
      const apiKeyToggle = qs("[data-ai-api-key-toggle]", aiPreprocessForm);
      if (apiKeyToggle) {
        apiKeyToggle.addEventListener("click", () => {
          const input = qs('input[name="api_key"]', aiPreprocessForm);
          if (input) {
            const nextVisible = input.type === "password";
            input.type = nextVisible ? "text" : "password";
            apiKeyToggle.dataset.visible = String(nextVisible);
            apiKeyToggle.innerHTML = nextVisible ? aiApiKeyHiddenIcon : aiApiKeyVisibleIcon;
            const nextLabel = nextVisible ? aiUi.hideApiKey : aiUi.showApiKey;
            apiKeyToggle.setAttribute("aria-label", nextLabel);
            apiKeyToggle.setAttribute("title", nextLabel);
          }
        });
      }
      const resetButton = document.getElementById("ai-preprocess-reset");
      if (resetButton) {
        resetButton.addEventListener("click", () => {
          const defaults = {
            api_key: "",
            base_url: "",
            timeout_seconds: "300",
          };
          Object.entries(defaults).forEach(([name, value]) => {
            const input = qs(`[name="${name}"]`, aiPreprocessForm);
            if (input) input.value = value;
          });
          const baseUrlInput = qs('input[name="base_url"]', aiPreprocessForm);
          const timeoutInput = qs('input[name="timeout_seconds"]', aiPreprocessForm);
          if (timeoutInput) timeoutInput.value = defaults.timeout_seconds;
          const nextProvider = providerOptions.find((item) => item.value === configuredProviderValue) || providerOptions[0] || noProviderOption;
          const nextProviderOptions = providerOptions.length ? providerOptions : providerSelectOptions;
          const nextModelOptions = nextProvider.disabled ? [noModelOption] : getVisibleModelOptions(nextProvider.value);
          const nextModel = nextModelOptions[0] || noModelOption;
          if (baseUrlInput) baseUrlInput.placeholder = nextProvider.baseUrl || "";
          updateAiSelect("provider", nextProvider, nextProviderOptions);
          updateAiSelect("model", nextModel, nextModelOptions);
          closeAiSelectMenus();
        });
      }
      aiPreprocessForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const formData = new FormData(aiPreprocessForm);
        const provider = String(formData.get("provider") || "").trim();
        const model = String(formData.get("model") || "").trim();
        if (!provider || !model || !hasAvailableAiModels) {
          alert(aiUi.saveUnavailable);
          return;
        }
        const orderEnabled = qs('input[name="order_enabled"]', aiPreprocessForm)?.checked || false;
        const emailEnabled = qs('input[name="email_enabled"]', aiPreprocessForm)?.checked || false;
        const payload = {
          enabled: orderEnabled || emailEnabled,
          order_enabled: orderEnabled,
          email_enabled: emailEnabled,
          provider,
          model,
          api_key: String(formData.get("api_key") || "").trim() || null,
          base_url: String(formData.get("base_url") || "").trim() || null,
          timeout_seconds: Number(formData.get("timeout_seconds") || 300),
        };
        try {
          await api("/ai-preprocess-settings", {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          await hydrateSettings();
        } catch (error) {
          alert(formatRequestError(error, translate("common.requestFailed")));
        }
      });
    }

    qsa("[data-session-revoke]", securityPanel || document).forEach((button) => {
      button.addEventListener("click", async () => {
        const sessionId = button.getAttribute("data-session-revoke");
        if (!sessionId) return;
        button.disabled = true;
        try {
          await api(`/auth/sessions/${sessionId}`, { method: "DELETE" });
          await hydrateSettings();
        } catch (error) {
          button.disabled = false;
          alert(formatRequestError(error, ui.sessionRevokeFailed));
        }
      });
    });

    const passwordButton = document.getElementById("settings-change-password");
    if (passwordButton) {
      passwordButton.addEventListener("click", async () => {
        const oldPassword = window.prompt(ui.passwordPromptCurrent);
        if (!oldPassword) return;
        const newPassword = window.prompt(ui.passwordPromptNew);
        if (!newPassword) return;
        if (newPassword.length < 8) {
          alert(ui.missingPassword);
          return;
        }
        const confirmPassword = window.prompt(ui.passwordPromptConfirm);
        if (newPassword !== confirmPassword) {
          alert(ui.passwordMismatch);
          return;
        }
        try {
          const result = await api("/auth/change-password", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              old_password: oldPassword,
              new_password: newPassword,
            }),
          });
          alert(result?.message || ui.passwordChanged);
          try {
            await api("/auth/logout", { method: "POST", skipAuthRedirect: true });
          } catch (error) {
            console.error(error);
          }
          clearAuthToken();
          redirectToLogin();
        } catch (error) {
          alert(formatRequestError(error, ui.passwordChangeFailed));
        }
      });
    }

    applyEnterpriseComponentSkin(document.body);
  };

  async function hydrateEmailManagement() {
    const searchInput = qs("[data-email-search-input]");
    const tabBtns = qsa(".email-tab-btn");
    const tabContents = qsa("[data-tab-content]");
    const accountFilter = qs("#email-account-filter");
    const platformFilter = qs("#email-platform-filter");
    const statusFilter = qs("#email-status-filter");
    const inboxPageSizeSelect = qs("#email-page-size");
    const inboxPrevBtn = qs("#email-prev-page");
    const inboxNextBtn = qs("#email-next-page");
    const inboxPageSummary = qs("#email-page-summary");
    const inboxPaginationIndicator = qs("#email-pagination-indicator");
    const eventPageSizeSelect = qs("#event-page-size");
    const eventPrevBtn = qs("#event-prev-page");
    const eventNextBtn = qs("#event-next-page");
    const eventPageSummary = qs("#event-page-summary");
    const eventPaginationIndicator = qs("#event-pagination-indicator");
    const outboxAccountFilter = qs("#outbox-account-filter");
    const outboxTypeFilter = qs("#outbox-type-filter");
    const outboxStatusFilter = qs("#outbox-status-filter");
    const outboxPageSizeSelect = qs("#outbox-page-size");
    const outboxPrevBtn = qs("#outbox-prev-page");
    const outboxNextBtn = qs("#outbox-next-page");
    const outboxPageSummary = qs("#outbox-page-summary");
    const outboxPaginationIndicator = qs("#outbox-pagination-indicator");
    const syncBtn = qs("#email-sync-btn");
    const syncSentBtn = qs("#outbox-sync-btn");
    const generateBtn = qs("#generate-reminders-btn");
    const composeBtn = qs("#compose-email-btn");
    const accountForm = qs("#email-account-form");
    const accountFormTitle = qs("#account-form-title");
    const accountResult = qs("#account-test-result");

    let activeTab = qsa(".email-tab-btn").find((btn) => btn.classList.contains("text-primary"))?.dataset.tab || "inbox";
    let emailAccounts = [];
    let editingAccountId = null;
    let searchDebounce = null;

    function clearPassiveSearchValue() {
      if (!searchInput || document.activeElement === searchInput) {
        return;
      }
      searchInput.value = "";
      delete searchInput.dataset.userEdited;
    }

    if (searchInput) {
      searchInput.setAttribute("autocomplete", "off");
      searchInput.setAttribute("autocapitalize", "off");
      searchInput.setAttribute("autocorrect", "off");
      searchInput.setAttribute("spellcheck", "false");
      searchInput.setAttribute("name", "q");
      searchInput.type = "search";
      clearPassiveSearchValue();
      window.setTimeout(clearPassiveSearchValue, 0);
      window.setTimeout(clearPassiveSearchValue, 120);
      window.setTimeout(clearPassiveSearchValue, 400);
      window.addEventListener("pageshow", clearPassiveSearchValue, { once: true });
    }

    const inboxState = { page: 1, pageSize: Number(inboxPageSizeSelect?.value || 10), total: 0, totalPages: 1 };
    const eventState = { page: 1, pageSize: Number(eventPageSizeSelect?.value || 10), total: 0, totalPages: 1 };
    const outboxState = { page: 1, pageSize: Number(outboxPageSizeSelect?.value || 10), total: 0, totalPages: 1 };

    function setSelectOptions(select, options, fallbackValue) {
      if (!select) {
        return;
      }
      const currentValue = fallbackValue ?? select.value;
      select.innerHTML = options
        .map((option) => `<option value="${escapeHtml(String(option.value))}">${escapeHtml(option.label)}</option>`)
        .join("");
      const nextValue = options.some((option) => String(option.value) === String(currentValue))
        ? String(currentValue)
        : String(options[0]?.value ?? "");
      select.value = nextValue;
    }

    function getEmailStatusMeta(status) {
      const mapping = {
        pending: { label: translate("emailPage.statusPending"), className: "stitch-ui-tag stitch-ui-tag-warning" },
        processed: { label: translate("emailPage.statusProcessed"), className: "stitch-ui-tag stitch-ui-tag-success" },
        failed: { label: translate("emailPage.statusFailed"), className: "stitch-ui-tag stitch-ui-tag-error" },
        draft: { label: translate("emailPage.statusDraft"), className: "stitch-ui-tag stitch-ui-tag-neutral" },
        queued: { label: translate("emailPage.statusQueued"), className: "stitch-ui-tag stitch-ui-tag-processing" },
        sent: { label: translate("emailPage.statusSent"), className: "stitch-ui-tag stitch-ui-tag-success" },
        auto_applied: { label: translate("emailPage.statusAutoApplied"), className: "stitch-ui-tag stitch-ui-tag-success" },
        manual_review: { label: translate("emailPage.statusManualReview"), className: "stitch-ui-tag stitch-ui-tag-warning" },
        rejected: { label: translate("emailPage.statusRejected"), className: "stitch-ui-tag stitch-ui-tag-error" },
      };
      return mapping[status] || { label: status || "-", className: "stitch-ui-tag stitch-ui-tag-neutral" };
    }

    function getOutboxTypeLabel(type) {
      const mapping = {
        travel_reminder: translate("emailPage.typeTravelReminder"),
        confirmation_request: translate("emailPage.typeConfirmationRequest"),
        custom: translate("emailPage.typeCustom"),
        mailbox_sent: translate("emailPage.typeMailboxSent"),
      };
      return mapping[type] || type || "-";
    }

    function getEventTypeLabel(type) {
      const mapping = {
        order_change: translate("emailPage.eventTypeOrderChange"),
        cancellation: translate("emailPage.eventTypeCancellation"),
        supplement: translate("emailPage.eventTypeSupplement"),
        confirmation: translate("emailPage.eventTypeConfirmation"),
        reminder: translate("emailPage.eventTypeReminder"),
        other: translate("emailPage.eventTypeOther"),
      };
      return mapping[type] || type || "-";
    }

    function getActiveKeyword() {
      if (!searchInput || searchInput.dataset.userEdited !== "true") {
        if (searchInput?.value) {
          clearPassiveSearchValue();
        }
        return "";
      }
      return searchInput.value.trim();
    }

    function showEmailSyncToast({ tone = "success", title, body, metrics = [] }) {
      const icon = tone === "danger" ? "error" : tone === "warning" ? "info" : "mark_email_read";
      showSystemToast({ tone, title, body, metrics, icon });
    }

    function showEmailConfirmDialog({ title, body, confirmLabel, cancelLabel }) {
      return new Promise((resolve) => {
        const existing = qs("[data-email-confirm-backdrop]");
        existing?.remove();

        const panel = document.createElement("div");
        panel.dataset.emailConfirmBackdrop = "true";
        panel.className = "stitch-ui-email-confirm-backdrop";
        panel.innerHTML = `
          <section class="stitch-ui-email-confirm" role="dialog" aria-modal="true" aria-labelledby="email-confirm-title">
            <div class="stitch-ui-email-confirm-icon">
              <span class="material-symbols-outlined">notifications_active</span>
            </div>
            <div class="stitch-ui-email-confirm-copy">
              <h4 id="email-confirm-title">${escapeHtml(title)}</h4>
              <p>${escapeHtml(body)}</p>
            </div>
            <div class="stitch-ui-email-confirm-actions">
              <button type="button" class="stitch-ui-btn" data-email-confirm-cancel>${escapeHtml(cancelLabel)}</button>
              <button type="button" class="stitch-ui-btn stitch-ui-btn-primary" data-email-confirm-action>${escapeHtml(confirmLabel)}</button>
            </div>
          </section>
        `;
        document.body.appendChild(panel);
        const cleanup = (value) => {
          panel.classList.remove("is-visible");
          window.setTimeout(() => panel.remove(), 180);
          resolve(value);
        };
        requestAnimationFrame(() => panel.classList.add("is-visible"));
        qs("[data-email-confirm-cancel]", panel)?.addEventListener("click", () => cleanup(false));
        qs("[data-email-confirm-action]", panel)?.addEventListener("click", () => cleanup(true));
        panel.addEventListener("click", (event) => {
          if (event.target === panel) {
            cleanup(false);
          }
        });
        const handleKeydown = (event) => {
          if (!panel.isConnected) {
            document.removeEventListener("keydown", handleKeydown);
            return;
          }
          if (event.key === "Escape") {
            document.removeEventListener("keydown", handleKeydown);
            cleanup(false);
          }
        };
        document.addEventListener("keydown", handleKeydown);
      });
    }

    function getDefaultComposeAccountId() {
      return outboxAccountFilter?.value || accountFilter?.value || emailAccounts[0]?.id || "";
    }

    function parseAddressList(value) {
      return String(value || "")
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean);
    }

    function buildComposeAccountOptions(selectedAccountId) {
      return emailAccounts
        .map((account) => {
          const label = account.display_name
            ? `${account.display_name} <${account.email_address}>`
            : account.email_address;
          const selected = String(account.id) === String(selectedAccountId) ? " selected" : "";
          return `<option value="${escapeHtml(String(account.id))}"${selected}>${escapeHtml(label)}</option>`;
        })
        .join("");
    }

    function showEmailComposeDialog() {
      return new Promise((resolve) => {
        const existing = qs("[data-email-compose-backdrop]");
        existing?.remove();

        const defaultAccountId = getDefaultComposeAccountId();
        const panel = document.createElement("div");
        panel.dataset.emailComposeBackdrop = "true";
        panel.className = "stitch-ui-email-confirm-backdrop stitch-ui-email-compose-backdrop";
        panel.innerHTML = `
          <section class="stitch-ui-email-compose" role="dialog" aria-modal="true" aria-labelledby="email-compose-title">
            <div class="stitch-ui-email-compose-header">
              <div class="stitch-ui-email-confirm-icon">
                <span class="material-symbols-outlined">edit</span>
              </div>
              <div class="stitch-ui-email-confirm-copy">
                <h4 id="email-compose-title">${escapeHtml(translate("emailPage.composeDialogTitle"))}</h4>
                <p>${escapeHtml(translate("emailPage.composeDialogBody"))}</p>
              </div>
              <button type="button" class="stitch-ui-email-sync-toast-close" data-email-compose-close aria-label="Close">
                <span class="material-symbols-outlined">close</span>
              </button>
            </div>
            <form class="stitch-ui-email-compose-form" data-email-compose-form>
              <label>
                <span>${escapeHtml(translate("emailPage.composeAccount"))}</span>
                <select name="email_account_id" required>
                  ${buildComposeAccountOptions(defaultAccountId)}
                </select>
              </label>
              <label>
                <span>${escapeHtml(translate("emailPage.composeTo"))}</span>
                <input name="to_address" type="email" required placeholder="${escapeHtml(translate("emailPage.composeToPlaceholder"))}" />
              </label>
              <label>
                <span>${escapeHtml(translate("emailPage.composeCc"))}</span>
                <input name="cc_addresses" type="text" placeholder="${escapeHtml(translate("emailPage.composeCcPlaceholder"))}" />
              </label>
              <label>
                <span>${escapeHtml(translate("emailPage.composeSubject"))}</span>
                <input name="subject" type="text" maxlength="500" required placeholder="${escapeHtml(translate("emailPage.composeSubjectPlaceholder"))}" />
              </label>
              <label class="stitch-ui-email-compose-message">
                <span>${escapeHtml(translate("emailPage.composeMessage"))}</span>
                <textarea name="body_text" required rows="8" placeholder="${escapeHtml(translate("emailPage.composeMessagePlaceholder"))}"></textarea>
              </label>
              <p class="stitch-ui-email-compose-error" data-email-compose-error hidden></p>
              <div class="stitch-ui-email-confirm-actions stitch-ui-email-compose-actions">
                <button type="button" class="stitch-ui-btn" data-email-compose-cancel>${escapeHtml(translate("emailPage.cancel"))}</button>
                <button type="submit" class="stitch-ui-btn" data-email-compose-mode="draft">${escapeHtml(translate("emailPage.composeSaveDraft"))}</button>
                <button type="submit" class="stitch-ui-btn stitch-ui-btn-primary" data-email-compose-mode="send">${escapeHtml(translate("emailPage.composeSendNow"))}</button>
              </div>
            </form>
          </section>
        `;

        document.body.appendChild(panel);
        const form = qs("[data-email-compose-form]", panel);
        const errorNode = qs("[data-email-compose-error]", panel);
        const firstInput = qs('input[name="to_address"]', panel);
        let submitMode = "draft";

        const cleanup = (value) => {
          panel.classList.remove("is-visible");
          document.removeEventListener("keydown", handleKeydown);
          window.setTimeout(() => panel.remove(), 180);
          resolve(value);
        };

        const setError = (message) => {
          if (!errorNode) {
            return;
          }
          errorNode.textContent = message;
          errorNode.hidden = !message;
        };

        const buildPayload = () => {
          const formData = new FormData(form);
          const accountId = String(formData.get("email_account_id") || "").trim();
          const toAddress = String(formData.get("to_address") || "").trim();
          const subject = String(formData.get("subject") || "").trim();
          const bodyText = String(formData.get("body_text") || "").trim();
          if (!accountId || !toAddress || !subject || !bodyText) {
            return null;
          }
          const ccAddresses = parseAddressList(formData.get("cc_addresses"));
          const payload = {
            email_account_id: Number(accountId),
            to_address: toAddress,
            cc_addresses: ccAddresses.length ? ccAddresses : null,
            subject,
            body_text: bodyText,
            email_type: "custom",
            status: "draft",
          };
          return payload;
        };

        requestAnimationFrame(() => panel.classList.add("is-visible"));
        window.setTimeout(() => firstInput?.focus(), 120);

        qsa("[data-email-compose-mode]", panel).forEach((button) => {
          button.addEventListener("click", () => {
            submitMode = button.dataset.emailComposeMode || "draft";
          });
        });

        qs("[data-email-compose-cancel]", panel)?.addEventListener("click", () => cleanup(null));
        qs("[data-email-compose-close]", panel)?.addEventListener("click", () => cleanup(null));
        panel.addEventListener("click", (event) => {
          if (event.target === panel) {
            cleanup(null);
          }
        });

        form?.addEventListener("submit", (event) => {
          event.preventDefault();
          const payload = buildPayload();
          if (!payload) {
            setError(translate("emailPage.composeValidation"));
            return;
          }
          cleanup({ payload, mode: submitMode });
        });

        function handleKeydown(event) {
          if (event.key === "Escape") {
            cleanup(null);
          }
        }

        document.addEventListener("keydown", handleKeydown);
      });
    }

    function updatePagination(state, summaryNode, indicatorNode, prevBtn, nextBtn) {
      const start = state.total === 0 ? 0 : (state.page - 1) * state.pageSize + 1;
      const end = state.total === 0 ? 0 : Math.min(state.total, state.page * state.pageSize);
      addClasses(summaryNode, "stitch-ui-pagination-summary");
      addClasses(indicatorNode, "stitch-ui-pagination-summary");
      addClasses(prevBtn, "stitch-ui-pagination-item", "stitch-ui-pagination-arrow");
      addClasses(nextBtn, "stitch-ui-pagination-item", "stitch-ui-pagination-arrow");
      addClasses(prevBtn?.parentElement, "stitch-ui-pagination-pages");
      addClasses(summaryNode?.parentElement, "stitch-ui-pagination");
      if (summaryNode) {
        summaryNode.textContent = translate("emailPage.pageSummary", {
          start,
          end,
          total: state.total,
        });
      }
      if (indicatorNode) {
        indicatorNode.textContent = translate("emailPage.paginationIndicator", {
          page: state.page,
          totalPages: state.totalPages,
        });
      }
      if (prevBtn) {
        prevBtn.disabled = state.page <= 1;
        prevBtn.classList.toggle("opacity-50", state.page <= 1);
        prevBtn.classList.toggle("is-disabled", state.page <= 1);
      }
      if (nextBtn) {
        nextBtn.disabled = state.page >= state.totalPages;
        nextBtn.classList.toggle("opacity-50", state.page >= state.totalPages);
        nextBtn.classList.toggle("is-disabled", state.page >= state.totalPages);
      }
    }

    function buildEmailIdBadge(messageId) {
      return `
        <button
          type="button"
          data-open-message="${escapeHtml(String(messageId))}"
          class="stitch-ui-chip"
        >
          ${escapeHtml(String(messageId))}
        </button>
      `;
    }

    function closeEmailDetail() {
      const panel = qs("#email-detail-panel");
      if (!panel) {
        return;
      }
      panel.classList.add("hidden");
      panel.classList.remove("flex");
    }

    function switchTab(tabName) {
      activeTab = tabName;
      tabBtns.forEach((btn) => {
        const isActive = btn.dataset.tab === tabName;
        btn.classList.toggle("border-primary", isActive);
        btn.classList.toggle("text-primary", isActive);
        btn.classList.toggle("border-transparent", !isActive);
        btn.classList.toggle("text-slate-500", !isActive);
        btn.classList.toggle("is-active", isActive);
      });
      tabContents.forEach((content) => {
        content.classList.toggle("hidden", content.dataset.tabContent !== tabName);
      });
    }

    function resetAccountForm() {
      editingAccountId = null;
      if (accountFormTitle) {
        accountFormTitle.textContent = translate("emailPage.addEmailAccount");
      }
      [
        ["#account-email", ""],
        ["#account-display-name", ""],
        ["#account-imap-host", "imap.gmail.com"],
        ["#account-imap-port", "993"],
        ["#account-imap-username", ""],
        ["#account-imap-password", ""],
        ["#account-smtp-host", "smtp.gmail.com"],
        ["#account-smtp-port", "587"],
        ["#account-smtp-username", ""],
        ["#account-smtp-password", ""],
        ["#account-sync-interval", "30"],
      ].forEach(([selector, value]) => {
        const input = qs(selector);
        if (input) {
          input.value = value;
        }
      });
      const syncEnabled = qs("#account-sync-enabled");
      if (syncEnabled) {
        syncEnabled.checked = true;
      }
      if (accountResult) {
        accountResult.classList.add("hidden");
        accountResult.textContent = "";
      }
    }

    function populateAccountForm(account) {
      editingAccountId = account.id;
      if (accountFormTitle) {
        accountFormTitle.textContent = translate("emailPage.updateEmailAccount");
      }
      const mappings = {
        "#account-email": account.email_address || "",
        "#account-display-name": account.display_name || "",
        "#account-imap-host": account.imap_host || "imap.gmail.com",
        "#account-imap-port": account.imap_port || 993,
        "#account-imap-username": account.imap_username || account.email_address || "",
        "#account-imap-password": "",
        "#account-smtp-host": account.smtp_host || "smtp.gmail.com",
        "#account-smtp-port": account.smtp_port || 587,
        "#account-smtp-username": account.smtp_username || account.email_address || "",
        "#account-smtp-password": "",
        "#account-sync-interval": account.sync_interval_minutes || 30,
      };
      Object.entries(mappings).forEach(([selector, value]) => {
        const input = qs(selector);
        if (input) {
          input.value = value;
        }
      });
      const syncEnabled = qs("#account-sync-enabled");
      if (syncEnabled) {
        syncEnabled.checked = Boolean(account.sync_enabled);
      }
      if (accountResult) {
        accountResult.classList.add("hidden");
        accountResult.textContent = "";
      }
      accountForm?.classList.remove("hidden");
    }

    function buildConnectionPayload() {
      const emailAddr = qs("#account-email")?.value.trim() || "";
      return {
        imap_host: qs("#account-imap-host")?.value.trim() || "imap.gmail.com",
        imap_port: parseInt(qs("#account-imap-port")?.value, 10) || 993,
        imap_username: qs("#account-imap-username")?.value.trim() || emailAddr,
        imap_password: qs("#account-imap-password")?.value || "",
        smtp_host: qs("#account-smtp-host")?.value.trim() || "smtp.gmail.com",
        smtp_port: parseInt(qs("#account-smtp-port")?.value, 10) || 587,
        smtp_username: qs("#account-smtp-username")?.value.trim() || emailAddr,
        smtp_password: qs("#account-smtp-password")?.value || "",
      };
    }

    function buildAccountPayload() {
      const emailAddr = qs("#account-email")?.value.trim() || "";
      const payload = {
        email_address: emailAddr,
        display_name: qs("#account-display-name")?.value.trim() || emailAddr,
        provider: "gmail",
        imap_host: qs("#account-imap-host")?.value.trim() || "imap.gmail.com",
        imap_port: parseInt(qs("#account-imap-port")?.value, 10) || 993,
        imap_username: qs("#account-imap-username")?.value.trim() || emailAddr,
        smtp_host: qs("#account-smtp-host")?.value.trim() || "smtp.gmail.com",
        smtp_port: parseInt(qs("#account-smtp-port")?.value, 10) || 587,
        smtp_username: qs("#account-smtp-username")?.value.trim() || emailAddr,
        sync_interval_minutes: parseInt(qs("#account-sync-interval")?.value, 10) || 30,
        sync_enabled: Boolean(qs("#account-sync-enabled")?.checked),
      };
      const imapPassword = qs("#account-imap-password")?.value || "";
      const smtpPassword = qs("#account-smtp-password")?.value || "";
      if (imapPassword) {
        payload.imap_password = imapPassword;
      }
      if (smtpPassword) {
        payload.smtp_password = smtpPassword;
      }
      return payload;
    }

    function renderStaticText() {
      setPlaceholder("[data-email-search-input]", translate("emailPage.searchPlaceholder"));
      setText("[data-email-title]", translate("emailPage.title"));
      setText("[data-email-subtitle]", translate("emailPage.subtitle"));
      setText('[data-email-tab="inbox"]', translate("emailPage.tabInbox"));
      setText('[data-email-tab="events"]', translate("emailPage.tabEvents"));
      setText('[data-email-tab="outbox"]', translate("emailPage.tabOutbox"));
      setText('[data-email-tab="settings"]', translate("emailPage.tabSettings"));
      setText("[data-email-sync-label]", translate("emailPage.syncNow"));
      setText("[data-email-sync-sent]", translate("emailPage.syncSent"));
      setText('[data-email-heading="emailMessageId"]', translate("emailPage.tableEmailMessageId"));
      setText('[data-email-heading="receivedAt"]', translate("emailPage.tableReceivedAt"));
      setText('[data-email-heading="from"]', translate("emailPage.tableFrom"));
      setText('[data-email-heading="subject"]', translate("emailPage.tableSubject"));
      setText('[data-email-heading="platform"]', translate("emailPage.tablePlatform"));
      setText('[data-email-heading="status"]', translate("emailPage.tableStatus"));
      setText('[data-email-heading="eventType"]', translate("emailPage.tableEventType"));
      setText('[data-email-heading="orderId"]', translate("emailPage.tableOrderId"));
      setText('[data-email-heading="confidence"]', translate("emailPage.tableConfidence"));
      setText('[data-email-heading="summary"]', translate("emailPage.tableSummary"));
      setText('[data-email-heading="actions"]', translate("emailPage.tableActions"));
      setText('[data-email-heading="sentAt"]', translate("emailPage.tableSentAt"));
      setText('[data-email-heading="to"]', translate("emailPage.tableTo"));
      setText('[data-email-heading="type"]', translate("emailPage.tableType"));
      setText("[data-email-generate-reminders]", translate("emailPage.generateReminders"));
      setText("[data-email-compose]", translate("emailPage.compose"));
      setText("[data-email-accounts-title]", translate("emailPage.emailAccounts"));
      setText("[data-email-add-account]", translate("emailPage.addAccount"));
      setText("[data-email-page-size-label]", translate("emailPage.pageSize"));
      setText("[data-email-event-page-size-label]", translate("emailPage.pageSize"));
      setText("[data-email-outbox-page-size-label]", translate("emailPage.pageSize"));
      setText('[data-email-label="emailAddress"]', translate("emailPage.emailAddress"));
      setText('[data-email-label="displayName"]', translate("emailPage.displayName"));
      setText('[data-email-label="imapHost"]', translate("emailPage.imapHost"));
      setText('[data-email-label="imapPort"]', translate("emailPage.imapPort"));
      setText('[data-email-label="imapUsername"]', translate("emailPage.imapUsername"));
      setText('[data-email-label="imapPassword"]', translate("emailPage.imapPassword"));
      setText('[data-email-label="smtpHost"]', translate("emailPage.smtpHost"));
      setText('[data-email-label="smtpPort"]', translate("emailPage.smtpPort"));
      setText('[data-email-label="smtpUsername"]', translate("emailPage.smtpUsername"));
      setText('[data-email-label="smtpPassword"]', translate("emailPage.smtpPassword"));
      setText('[data-email-label="syncInterval"]', translate("emailPage.syncInterval"));
      setText('[data-email-label="enableSync"]', translate("emailPage.enableSync"));
      setText("[data-email-test-connection]", translate("emailPage.testConnection"));
      setText("[data-email-save-account]", translate("emailPage.saveAccount"));
      setText("[data-email-cancel]", translate("emailPage.cancel"));
      setPlaceholder("#account-email", translate("emailPage.emailPlaceholder"));
      setPlaceholder("#account-display-name", translate("emailPage.displayNamePlaceholder"));
      if (inboxPrevBtn) inboxPrevBtn.textContent = translate("emailPage.previousPage");
      if (inboxNextBtn) inboxNextBtn.textContent = translate("emailPage.nextPage");
      if (eventPrevBtn) eventPrevBtn.textContent = translate("emailPage.previousPage");
      if (eventNextBtn) eventNextBtn.textContent = translate("emailPage.nextPage");
      if (outboxPrevBtn) outboxPrevBtn.textContent = translate("emailPage.previousPage");
      if (outboxNextBtn) outboxNextBtn.textContent = translate("emailPage.nextPage");

      setSelectOptions(platformFilter, [
        { value: "", label: translate("emailPage.allPlatforms") },
        { value: "kkday", label: "KKday" },
        { value: "klook", label: "Klook" },
      ]);
      setSelectOptions(statusFilter, [
        { value: "", label: translate("emailPage.allMessageStatus") },
        { value: "pending", label: translate("emailPage.statusPending") },
        { value: "processed", label: translate("emailPage.statusProcessed") },
        { value: "failed", label: translate("emailPage.statusFailed") },
      ]);
      setSelectOptions(qs("#event-type-filter"), [
        { value: "", label: translate("emailPage.allEventTypes") },
        { value: "order_change", label: translate("emailPage.eventTypeOrderChange") },
        { value: "cancellation", label: translate("emailPage.eventTypeCancellation") },
        { value: "supplement", label: translate("emailPage.eventTypeSupplement") },
        { value: "confirmation", label: translate("emailPage.eventTypeConfirmation") },
        { value: "reminder", label: translate("emailPage.eventTypeReminder") },
        { value: "other", label: translate("emailPage.eventTypeOther") },
      ]);
      setSelectOptions(qs("#event-status-filter"), [
        { value: "", label: translate("emailPage.allStatus") },
        { value: "pending", label: translate("emailPage.statusPending") },
        { value: "auto_applied", label: translate("emailPage.statusAutoApplied") },
        { value: "manual_review", label: translate("emailPage.statusManualReview") },
        { value: "rejected", label: translate("emailPage.statusRejected") },
      ]);
      setSelectOptions(outboxTypeFilter, [
        { value: "", label: translate("emailPage.allTypes") },
        { value: "travel_reminder", label: translate("emailPage.typeTravelReminder") },
        { value: "confirmation_request", label: translate("emailPage.typeConfirmationRequest") },
        { value: "custom", label: translate("emailPage.typeCustom") },
        { value: "mailbox_sent", label: translate("emailPage.typeMailboxSent") },
      ]);
      setSelectOptions(outboxStatusFilter, [
        { value: "", label: translate("emailPage.allOutboxStatus") },
        { value: "draft", label: translate("emailPage.statusDraft") },
        { value: "queued", label: translate("emailPage.statusQueued") },
        { value: "sent", label: translate("emailPage.statusSent") },
        { value: "failed", label: translate("emailPage.statusFailed") },
      ]);
      if (accountFormTitle && !editingAccountId) {
        accountFormTitle.textContent = translate("emailPage.addEmailAccount");
      }
    }

    async function refreshEmailAccounts() {
      const inboxAccountValue = accountFilter?.value || "";
      const outboxAccountValue = outboxAccountFilter?.value || "";
      try {
        emailAccounts = await api("/email-accounts");
      } catch (error) {
        emailAccounts = [];
      }
      const accountOptions = [{ value: "", label: translate("emailPage.allAccounts") }].concat(
        emailAccounts.map((account) => ({
          value: account.id,
          label: account.email_address,
        })),
      );
      setSelectOptions(accountFilter, accountOptions, inboxAccountValue);
      setSelectOptions(outboxAccountFilter, accountOptions, outboxAccountValue);
      await loadAccounts();
    }

    async function loadInbox() {
      const params = new URLSearchParams();
      if (accountFilter?.value) params.set("email_account_id", accountFilter.value);
      if (platformFilter?.value) params.set("source_platform", platformFilter.value);
      if (statusFilter?.value) params.set("processing_status", statusFilter.value);
      if (getActiveKeyword()) params.set("keyword", getActiveKeyword());
      params.set("page", String(inboxState.page));
      params.set("page_size", String(inboxState.pageSize));

      const tbody = qs("#email-inbox-body");
      if (!tbody) {
        return;
      }

      let response;
      try {
        response = await api(`/email-messages?${params.toString()}`);
      } catch (error) {
        tbody.innerHTML = `<tr><td colspan="6" class="px-6 py-8 text-center text-red-500">${escapeHtml(formatRequestError(error, translate("emailPage.syncFailed")))}</td></tr>`;
        return;
      }

      inboxState.total = response.total || 0;
      inboxState.totalPages = response.total_pages || 1;
      updatePagination(inboxState, inboxPageSummary, inboxPaginationIndicator, inboxPrevBtn, inboxNextBtn);
      tbody.innerHTML = "";

      if (!response.items || response.items.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="px-6 py-8 text-center text-slate-400">${translate("emailPage.noMessages")}</td></tr>`;
        return;
      }

      response.items.forEach((msg) => {
        const statusMeta = getEmailStatusMeta(msg.processing_status);
        const row = document.createElement("tr");
        row.className = "border-b border-outline-variant/10 hover:bg-surface-container-low/50 cursor-pointer";
        row.innerHTML = `
          <td class="px-6 py-3">${buildEmailIdBadge(msg.id)}</td>
          <td class="px-6 py-3 text-slate-500">${escapeHtml(formatDateTime(msg.received_at))}</td>
          <td class="px-6 py-3">${escapeHtml(msg.from_name || msg.from_address || "-")}</td>
          <td class="px-6 py-3">${escapeHtml(msg.subject || "-")}</td>
          <td class="px-6 py-3"><span class="stitch-ui-tag stitch-ui-tag-neutral">${escapeHtml(msg.source_platform || "-")}</span></td>
          <td class="px-6 py-3"><span class="${statusMeta.className}">${escapeHtml(statusMeta.label)}</span></td>
        `;
        row.addEventListener("click", () => showEmailDetail(msg.id));
        tbody.appendChild(row);
      });
      qsa("[data-open-message]", tbody).forEach((btn) => {
        btn.addEventListener("click", async (event) => {
          event.stopPropagation();
          await showEmailDetail(btn.dataset.openMessage);
        });
      });
      applyEnterpriseComponentSkin(tbody.closest("[data-tab-content]") || tbody);
    }

    async function showEmailDetail(messageId) {
      let msg;
      try {
        msg = await api(`/email-messages/${messageId}`);
      } catch (error) {
        return;
      }
      const panel = qs("#email-detail-panel");
      if (!panel) {
        return;
      }
      panel.classList.remove("hidden");
      panel.classList.add("flex");
      qs("#email-detail-subject").textContent = msg.subject || "-";
      qs("#email-detail-from").textContent = msg.from_name ? `${msg.from_name} <${msg.from_address}>` : (msg.from_address || "-");
      qs("#email-detail-date").textContent = formatDateTime(msg.received_at);
      qs("#email-detail-platform").textContent = msg.source_platform || "-";
      qs("#email-detail-body").textContent = msg.body_text || translate("emailPage.detailNoTextContent");
      const detailLabels = qsa("[data-email-detail-label]");
      if (detailLabels[0]) detailLabels[0].childNodes[0].textContent = `${translate("emailPage.detailFrom")}: `;
      if (detailLabels[1]) detailLabels[1].childNodes[0].textContent = `${translate("emailPage.detailReceived")}: `;
      if (detailLabels[2]) detailLabels[2].childNodes[0].textContent = `${translate("emailPage.detailPlatform")}: `;
    }

    async function loadEvents() {
      const params = new URLSearchParams();
      const eventType = qs("#event-type-filter")?.value || "";
      const eventStatus = qs("#event-status-filter")?.value || "";
      if (eventType) params.set("event_type", eventType);
      if (eventStatus) params.set("status", eventStatus);
      params.set("page", String(eventState.page));
      params.set("page_size", String(eventState.pageSize));

      const tbody = qs("#email-events-body");
      if (!tbody) {
        return;
      }

      let response;
      try {
        response = await api(`/email-events?${params.toString()}`);
      } catch (error) {
        tbody.innerHTML = `<tr><td colspan="8" class="px-6 py-8 text-center text-red-500">${escapeHtml(formatRequestError(error, translate("common.requestFailed")))}</td></tr>`;
        return;
      }

      eventState.total = response.total || 0;
      eventState.totalPages = response.total_pages || 1;
      updatePagination(eventState, eventPageSummary, eventPaginationIndicator, eventPrevBtn, eventNextBtn);
      tbody.innerHTML = "";
      if (!response.items || response.items.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" class="px-6 py-8 text-center text-slate-400">${translate("emailPage.noEvents")}</td></tr>`;
        return;
      }

      response.items.forEach((evt) => {
        const statusMeta = getEmailStatusMeta(evt.status);
        const platform = evt.extracted_data?.platform || "-";
        const summary = evt.extracted_data?.summary || "-";
        const row = document.createElement("tr");
        row.className = "border-b border-outline-variant/10 hover:bg-surface-container-low/50";
        row.innerHTML = `
          <td class="px-6 py-3">${buildEmailIdBadge(evt.email_message_id)}</td>
          <td class="px-6 py-3"><span class="stitch-ui-tag stitch-ui-tag-neutral">${escapeHtml(getEventTypeLabel(evt.event_type))}</span></td>
          <td class="px-6 py-3">${escapeHtml(evt.order_id || "-")}</td>
          <td class="px-6 py-3">${escapeHtml(platform)}</td>
          <td class="px-6 py-3">${evt.confidence !== null ? `${(Number(evt.confidence) * 100).toFixed(0)}%` : "-"}</td>
          <td class="px-6 py-3"><span class="${statusMeta.className}">${escapeHtml(statusMeta.label)}</span></td>
          <td class="px-6 py-3 text-slate-500">${escapeHtml(summary)}</td>
          <td class="px-6 py-3">
            ${(evt.status === "pending" || evt.status === "manual_review")
              ? `
                <button class="mr-2 text-xs font-bold text-green-600 hover:underline" data-approve="${evt.id}">${translate("emailPage.approve")}</button>
                <button class="text-xs font-bold text-red-600 hover:underline" data-reject="${evt.id}">${translate("emailPage.reject")}</button>
              `
              : ""}
          </td>
        `;
        tbody.appendChild(row);
      });
      qsa("[data-open-message]", tbody).forEach((btn) => {
        btn.addEventListener("click", async () => {
          await showEmailDetail(btn.dataset.openMessage);
        });
      });

      qsa("[data-approve]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await api(`/email-events/${btn.dataset.approve}/review`, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ action: "apply" }),
            });
            await loadEvents();
          } catch (error) {
            alert(formatRequestError(error, translate("emailPage.approveFailed")));
          }
        });
      });

      qsa("[data-reject]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await api(`/email-events/${btn.dataset.reject}/review`, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ action: "reject" }),
            });
            await loadEvents();
          } catch (error) {
            alert(formatRequestError(error, translate("emailPage.rejectFailed")));
          }
        });
      });
      applyEnterpriseComponentSkin(tbody.closest("[data-tab-content]") || tbody);
    }

    async function loadOutbox() {
      const params = new URLSearchParams();
      if (outboxAccountFilter?.value) params.set("email_account_id", outboxAccountFilter.value);
      if (outboxTypeFilter?.value) params.set("email_type", outboxTypeFilter.value);
      if (outboxStatusFilter?.value) params.set("status", outboxStatusFilter.value);
      if (getActiveKeyword()) params.set("keyword", getActiveKeyword());
      params.set("page", String(outboxState.page));
      params.set("page_size", String(outboxState.pageSize));

      const tbody = qs("#email-outbox-body");
      if (!tbody) {
        return;
      }

      let response;
      try {
        response = await api(`/email-outbox?${params.toString()}`);
      } catch (error) {
        tbody.innerHTML = `<tr><td colspan="6" class="px-6 py-8 text-center text-red-500">${escapeHtml(formatRequestError(error, translate("common.requestFailed")))}</td></tr>`;
        return;
      }

      outboxState.total = response.total || 0;
      outboxState.totalPages = response.total_pages || 1;
      updatePagination(outboxState, outboxPageSummary, outboxPaginationIndicator, outboxPrevBtn, outboxNextBtn);
      tbody.innerHTML = "";

      if (!response.items || response.items.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="px-6 py-8 text-center text-slate-400">${translate("emailPage.noOutboxItems")}</td></tr>`;
        return;
      }

      response.items.forEach((item) => {
        const statusMeta = getEmailStatusMeta(item.status);
        const sentAt = item.sent_at || item.scheduled_at || item.created_at;
        const allowActions = item.status === "draft" || item.status === "queued" || item.status === "failed";
        const row = document.createElement("tr");
        row.className = "border-b border-outline-variant/10 hover:bg-surface-container-low/50";
        row.innerHTML = `
          <td class="px-6 py-3 text-slate-500">${escapeHtml(formatDateTime(sentAt))}</td>
          <td class="px-6 py-3">${escapeHtml(item.to_address || "-")}</td>
          <td class="px-6 py-3">${escapeHtml(item.subject || "-")}</td>
          <td class="px-6 py-3"><span class="stitch-ui-tag stitch-ui-tag-neutral">${escapeHtml(getOutboxTypeLabel(item.email_type))}</span></td>
          <td class="px-6 py-3"><span class="${statusMeta.className}">${escapeHtml(statusMeta.label)}</span></td>
          <td class="px-6 py-3">
            ${allowActions
              ? `
                <button class="mr-2 text-xs font-bold text-primary hover:underline" data-send-outbox="${item.id}">${translate("emailPage.send")}</button>
                <button class="text-xs font-bold text-red-600 hover:underline" data-delete-outbox="${item.id}">${translate("emailPage.delete")}</button>
              `
              : '<span class="text-xs text-slate-400">-</span>'}
          </td>
        `;
        tbody.appendChild(row);
      });
      qsa("[data-send-outbox]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await api(`/email-outbox/${btn.dataset.sendOutbox}/send`, { method: "POST" });
            await loadOutbox();
          } catch (error) {
            showEmailSyncToast({
              tone: "danger",
              title: translate("emailPage.sendFailed"),
              body: formatRequestError(error, translate("emailPage.sendFailed")),
            });
          }
        });
      });

      qsa("[data-delete-outbox]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          const shouldDelete = await showEmailConfirmDialog({
            title: translate("emailPage.delete"),
            body: translate("emailPage.outboxDeleteConfirm"),
            confirmLabel: translate("emailPage.delete"),
            cancelLabel: translate("emailPage.cancel"),
          });
          if (!shouldDelete) {
            return;
          }
          try {
            await api(`/email-outbox/${btn.dataset.deleteOutbox}`, { method: "DELETE" });
            await loadOutbox();
          } catch (error) {
            showEmailSyncToast({
              tone: "danger",
              title: translate("emailPage.deleteFailed"),
              body: formatRequestError(error, translate("emailPage.deleteFailed")),
            });
          }
        });
      });
      applyEnterpriseComponentSkin(tbody.closest("[data-tab-content]") || tbody);
    }

    async function loadAccounts() {
      const list = qs("#email-accounts-list");
      if (!list) {
        return;
      }
      list.innerHTML = "";
      if (!emailAccounts.length) {
        list.innerHTML = `<p class="text-sm text-slate-400">${translate("emailPage.noAccounts")}</p>`;
        return;
      }

      emailAccounts.forEach((account) => {
        const statusLabel = account.sync_enabled ? translate("emailPage.syncOn") : translate("emailPage.syncOff");
        const lastSync = account.last_synced_at
          ? `${translate("emailPage.lastSync")}: ${formatDateTime(account.last_synced_at)}`
          : translate("emailPage.neverSynced");
        const card = document.createElement("div");
        card.className = "rounded-xl border border-outline-variant/10 bg-surface-container-lowest p-5 shadow-sm";
        card.innerHTML = `
          <div class="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h5 class="font-headline font-bold text-primary">${escapeHtml(account.email_address)}</h5>
              <p class="text-xs text-slate-500">${escapeHtml(account.display_name)} &middot; ${escapeHtml(account.provider)}</p>
              <p class="mt-2 text-[11px] text-slate-400">${escapeHtml(lastSync)}</p>
            </div>
            <div class="flex flex-wrap items-center gap-3">
              <span class="${account.sync_enabled ? "stitch-ui-tag stitch-ui-tag-success" : "stitch-ui-tag stitch-ui-tag-neutral"}">${escapeHtml(statusLabel)}</span>
              <button class="text-xs font-bold text-primary hover:underline" data-edit-account="${account.id}">${translate("emailPage.edit")}</button>
              <button class="text-xs font-bold text-red-600 hover:underline" data-delete-account="${account.id}">${translate("emailPage.delete")}</button>
            </div>
          </div>
        `;
        list.appendChild(card);
      });
      qsa("[data-edit-account]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const account = emailAccounts.find((item) => String(item.id) === String(btn.dataset.editAccount));
          if (account) {
            populateAccountForm(account);
          }
        });
      });

      qsa("[data-delete-account]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          if (!confirm(translate("emailPage.accountDeleteConfirm"))) {
            return;
          }
          try {
            await api(`/email-accounts/${btn.dataset.deleteAccount}`, { method: "DELETE" });
            await refreshEmailAccounts();
            await loadInbox();
            await loadOutbox();
          } catch (error) {
            alert(formatRequestError(error, translate("emailPage.accountDeleteFailed")));
          }
        });
      });
      applyEnterpriseComponentSkin(list.parentElement || list);
    }

    renderStaticText();
    await refreshEmailAccounts();
    resetAccountForm();
    switchTab(activeTab);

    tabBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        switchTab(btn.dataset.tab);
      });
    });

    qs("#email-detail-close")?.addEventListener("click", closeEmailDetail);
    qs("[data-email-detail-backdrop]")?.addEventListener("click", closeEmailDetail);
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        closeEmailDetail();
      }
    });

    syncBtn?.addEventListener("click", async () => {
      let accountId = accountFilter?.value || "";
      if (!accountId && emailAccounts[0]) {
        accountId = emailAccounts[0].id;
      }
      if (!accountId) {
        showEmailSyncToast({
          tone: "warning",
          title: translate("emailPage.noAccountConfigured"),
          body: translate("emailPage.syncFailed"),
        });
        return;
      }
      syncBtn.disabled = true;
      qs("[data-email-sync-label]")?.replaceChildren(document.createTextNode(translate("emailPage.syncing")));
      try {
        const result = await api(`/email-accounts/${accountId}/sync`, { method: "POST" });
        showEmailSyncToast({
          tone: "success",
          title: translate("emailPage.inboxSyncToastTitle"),
          body: translate("emailPage.inboxSyncToastBody"),
          metrics: [
            { label: translate("emailPage.inboxSyncToastSynced"), value: result.synced_count ?? 0 },
            { label: translate("emailPage.inboxSyncToastParsed"), value: result.parsed_count ?? 0 },
            { label: translate("emailPage.inboxSyncToastMatched"), value: result.matched_count ?? 0 },
          ],
        });
        inboxState.page = 1;
        await refreshEmailAccounts();
        await loadInbox();
        await loadEvents();
      } catch (error) {
        showEmailSyncToast({
          tone: "danger",
          title: translate("emailPage.syncFailed"),
          body: formatRequestError(error, translate("emailPage.syncFailed")),
        });
      } finally {
        syncBtn.disabled = false;
        qs("[data-email-sync-label]")?.replaceChildren(document.createTextNode(translate("emailPage.syncNow")));
      }
    });

    composeBtn?.addEventListener("click", async () => {
      if (!emailAccounts.length) {
        showEmailSyncToast({
          tone: "warning",
          title: translate("emailPage.noAccountConfigured"),
          body: translate("emailPage.composeNoAccountBody"),
        });
        return;
      }

      const composeResult = await showEmailComposeDialog();
      if (!composeResult) {
        return;
      }

      composeBtn.disabled = true;
      try {
        const created = await api("/email-outbox", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(composeResult.payload),
        });
        let finalItem = created;
        if (composeResult.mode === "send") {
          finalItem = await api(`/email-outbox/${created.id}/send`, { method: "POST" });
        }

        if (outboxAccountFilter) {
          outboxAccountFilter.value = String(composeResult.payload.email_account_id);
        }
        if (outboxTypeFilter) {
          outboxTypeFilter.value = "custom";
        }
        if (outboxStatusFilter) {
          outboxStatusFilter.value = composeResult.mode === "draft" ? "draft" : "";
        }
        if (searchInput) {
          searchInput.value = "";
          delete searchInput.dataset.userEdited;
        }
        outboxState.page = 1;
        switchTab("outbox");
        await loadOutbox();

        if (composeResult.mode === "send" && finalItem.status !== "sent") {
          showEmailSyncToast({
            tone: "danger",
            title: translate("emailPage.composeSendFailedTitle"),
            body: finalItem.error_message || translate("emailPage.sendFailed"),
          });
          return;
        }

        showEmailSyncToast({
          tone: "success",
          title: composeResult.mode === "send"
            ? translate("emailPage.composeSendCompletedTitle")
            : translate("emailPage.composeDraftSavedTitle"),
          body: composeResult.mode === "send"
            ? translate("emailPage.composeSendCompletedBody")
            : translate("emailPage.composeDraftSavedBody"),
        });
      } catch (error) {
        showEmailSyncToast({
          tone: "danger",
          title: composeResult.mode === "send"
            ? translate("emailPage.composeSendFailedTitle")
            : translate("emailPage.saveFailed"),
          body: formatRequestError(error, translate("common.requestFailed")),
        });
      } finally {
        composeBtn.disabled = false;
      }
    });

    syncSentBtn?.addEventListener("click", async () => {
      let accountId = outboxAccountFilter?.value || accountFilter?.value || "";
      if (!accountId && emailAccounts[0]) {
        accountId = emailAccounts[0].id;
      }
      if (!accountId) {
        showEmailSyncToast({
          tone: "warning",
          title: translate("emailPage.noAccountConfigured"),
          body: translate("emailPage.syncFailed"),
        });
        return;
      }
      syncSentBtn.disabled = true;
      qs("[data-email-sync-sent]")?.replaceChildren(document.createTextNode(translate("emailPage.syncingSent")));
      try {
        const result = await api(`/email-accounts/${accountId}/sync-sent`, { method: "POST" });
        showEmailSyncToast({
          tone: "success",
          title: translate("emailPage.outboxSyncToastTitle"),
          body: translate("emailPage.outboxSyncToastBody"),
          metrics: [
            { label: translate("emailPage.outboxSyncToastSynced"), value: result.synced_count ?? 0 },
          ],
        });
        if (outboxAccountFilter) {
          outboxAccountFilter.value = String(accountId);
        }
        if (outboxTypeFilter) {
          outboxTypeFilter.value = "mailbox_sent";
        }
        if (outboxStatusFilter) {
          outboxStatusFilter.value = "sent";
        }
        if (searchInput) {
          searchInput.value = "";
        }
        outboxState.page = 1;
        switchTab("outbox");
        await loadOutbox();
      } catch (error) {
        showEmailSyncToast({
          tone: "danger",
          title: translate("emailPage.syncFailed"),
          body: formatRequestError(error, translate("emailPage.syncFailed")),
        });
      } finally {
        syncSentBtn.disabled = false;
        qs("[data-email-sync-sent]")?.replaceChildren(document.createTextNode(translate("emailPage.syncSent")));
      }
    });

    generateBtn?.addEventListener("click", async () => {
      const accountId = outboxAccountFilter?.value || accountFilter?.value || emailAccounts[0]?.id;
      if (!accountId) {
        showEmailSyncToast({
          tone: "warning",
          title: translate("emailPage.noAccountConfigured"),
          body: translate("emailPage.generateFailed"),
        });
        return;
      }
      const shouldGenerate = await showEmailConfirmDialog({
        title: translate("emailPage.reminderConfirmTitle"),
        body: translate("emailPage.reminderConfirmBody"),
        confirmLabel: translate("emailPage.reminderConfirmAction"),
        cancelLabel: translate("emailPage.reminderConfirmCancel"),
      });
      if (!shouldGenerate) {
        return;
      }
      try {
        const result = await api("/email-outbox/generate-reminders", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email_account_id: Number(accountId), days_before: 3 }),
        });
        showEmailSyncToast({
          tone: "success",
          title: translate("emailPage.reminderGeneratedTitle"),
          body: result.message || translate("common.completed"),
        });
        outboxState.page = 1;
        await loadOutbox();
      } catch (error) {
        showEmailSyncToast({
          tone: "danger",
          title: translate("emailPage.generateFailed"),
          body: formatRequestError(error, translate("emailPage.generateFailed")),
        });
      }
    });

    ["#email-account-filter", "#email-platform-filter", "#email-status-filter"].forEach((selector) => {
      qs(selector)?.addEventListener("change", async () => {
        inboxState.page = 1;
        await loadInbox();
      });
    });
    inboxPageSizeSelect?.addEventListener("change", async () => {
      inboxState.pageSize = Number(inboxPageSizeSelect.value || 10);
      inboxState.page = 1;
      await loadInbox();
    });
    inboxPrevBtn?.addEventListener("click", async () => {
      if (inboxState.page > 1) {
        inboxState.page -= 1;
        await loadInbox();
      }
    });
    inboxNextBtn?.addEventListener("click", async () => {
      if (inboxState.page < inboxState.totalPages) {
        inboxState.page += 1;
        await loadInbox();
      }
    });

    ["#event-type-filter", "#event-status-filter"].forEach((selector) => {
      qs(selector)?.addEventListener("change", async () => {
        eventState.page = 1;
        await loadEvents();
      });
    });
    eventPageSizeSelect?.addEventListener("change", async () => {
      eventState.pageSize = Number(eventPageSizeSelect.value || 10);
      eventState.page = 1;
      await loadEvents();
    });
    eventPrevBtn?.addEventListener("click", async () => {
      if (eventState.page > 1) {
        eventState.page -= 1;
        await loadEvents();
      }
    });
    eventNextBtn?.addEventListener("click", async () => {
      if (eventState.page < eventState.totalPages) {
        eventState.page += 1;
        await loadEvents();
      }
    });

    ["#outbox-account-filter", "#outbox-type-filter", "#outbox-status-filter"].forEach((selector) => {
      qs(selector)?.addEventListener("change", async () => {
        outboxState.page = 1;
        await loadOutbox();
      });
    });
    outboxPageSizeSelect?.addEventListener("change", async () => {
      outboxState.pageSize = Number(outboxPageSizeSelect.value || 10);
      outboxState.page = 1;
      await loadOutbox();
    });
    outboxPrevBtn?.addEventListener("click", async () => {
      if (outboxState.page > 1) {
        outboxState.page -= 1;
        await loadOutbox();
      }
    });
    outboxNextBtn?.addEventListener("click", async () => {
      if (outboxState.page < outboxState.totalPages) {
        outboxState.page += 1;
        await loadOutbox();
      }
    });

    searchInput?.addEventListener("input", () => {
      if (document.activeElement !== searchInput) {
        clearPassiveSearchValue();
        return;
      }
      searchInput.dataset.userEdited = "true";
      clearTimeout(searchDebounce);
      searchDebounce = setTimeout(async () => {
        if (activeTab === "inbox") {
          inboxState.page = 1;
          await loadInbox();
          return;
        }
        if (activeTab === "events") {
          eventState.page = 1;
          await loadEvents();
          return;
        }
        if (activeTab === "outbox") {
          outboxState.page = 1;
          await loadOutbox();
        }
      }, 250);
    });
    searchInput?.addEventListener("search", () => {
      if (document.activeElement !== searchInput) {
        clearPassiveSearchValue();
        return;
      }
      searchInput.dataset.userEdited = "true";
    });

    qs("#add-email-account-btn")?.addEventListener("click", () => {
      resetAccountForm();
      accountForm?.classList.remove("hidden");
    });

    qs("#account-cancel-btn")?.addEventListener("click", () => {
      accountForm?.classList.add("hidden");
      resetAccountForm();
    });

    qs("#account-test-btn")?.addEventListener("click", async () => {
      const payload = buildConnectionPayload();
      if (!payload.imap_username || !payload.imap_password || !payload.smtp_username || !payload.smtp_password) {
        accountResult?.classList.remove("hidden");
        accountResult.textContent = translate("emailPage.createValidation");
        accountResult.className = "mt-4 rounded-lg p-3 text-sm bg-red-50 text-red-700";
        return;
      }
      if (!accountResult) {
        return;
      }
      accountResult.classList.remove("hidden");
      accountResult.textContent = translate("emailPage.testingConnection");
      accountResult.className = "mt-4 rounded-lg p-3 text-sm bg-yellow-50 text-yellow-700";
      try {
        await api("/email-accounts/test-connection", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        accountResult.textContent = translate("emailPage.connectionSuccessful");
        accountResult.className = "mt-4 rounded-lg p-3 text-sm bg-green-50 text-green-700";
      } catch (error) {
        accountResult.textContent = `${translate("emailPage.connectionFailedPrefix")}${formatRequestError(error, translate("common.requestFailed"))}`;
        accountResult.className = "mt-4 rounded-lg p-3 text-sm bg-red-50 text-red-700";
      }
    });

    qs("#account-save-btn")?.addEventListener("click", async () => {
      const payload = buildAccountPayload();
      if (!payload.email_address) {
        alert(translate("emailPage.updateValidation"));
        return;
      }
      if (!editingAccountId && (!payload.imap_password || !payload.smtp_password)) {
        alert(translate("emailPage.createValidation"));
        return;
      }
      try {
        if (editingAccountId) {
          await api(`/email-accounts/${editingAccountId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          alert(translate("emailPage.accountUpdated"));
        } else {
          await api("/email-accounts", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          alert(translate("emailPage.accountSaved"));
        }
        await refreshEmailAccounts();
        await loadInbox();
        await loadOutbox();
        accountForm?.classList.add("hidden");
        resetAccountForm();
      } catch (error) {
        alert(formatRequestError(
          error,
          editingAccountId ? translate("emailPage.updateFailed") : translate("emailPage.saveFailed"),
        ));
      }
    });

    await loadInbox();
    await loadEvents();
    await loadOutbox();
    applyEnterpriseComponentSkin(document.body);
  }

  async function renderCurrentPage() {
    try {
      if (location.pathname.endsWith("/login.html")) {
        markAppReady();
        return;
      }

      injectLanguageSwitcher();
      applyShellTranslations();

      const user = await ensureAuthenticated();
      if (!user) {
        return;
      }

      applyAuthenticatedShell(user);
      if (!ensurePageAccess(user)) {
        return;
      }

      if (location.pathname.endsWith("/dashboard.html")) {
        await hydrateDashboard();
      } else if (location.pathname.endsWith("/fulfillment-center.html")) {
        await hydrateFulfillment();
      } else if (location.pathname.endsWith("/order-stats.html")) {
        await hydrateOrderStats();
      } else if (location.pathname.endsWith("/import-export.html")) {
        await hydrateImports();
      } else if (location.pathname.endsWith("/settings.html")) {
        await hydrateSettings();
      } else if (location.pathname.endsWith("/email-management.html")) {
        await hydrateEmailManagement();
      }
      applyEnterpriseComponentSkin(document.body);
    } catch (error) {
      console.error(error);
    } finally {
      markAppReady();
    }
  }

  renderCurrentPage();
})();
