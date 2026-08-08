namespace TradeObjTest
{
    partial class Form1
    {
        /// <summary>
        /// Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        /// Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
                Fini();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        /// <summary>
        /// Required method for Designer support - do not modify
        /// the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            this.label1 = new System.Windows.Forms.Label();
            this.txtUID = new System.Windows.Forms.TextBox();
            this.txtPwd = new System.Windows.Forms.TextBox();
            this.label2 = new System.Windows.Forms.Label();
            this.btnLogin = new System.Windows.Forms.Button();
            this.btnStkNewOrder = new System.Windows.Forms.Button();
            this.btnStkQryOrder = new System.Windows.Forms.Button();
            this.btnConnect = new System.Windows.Forms.Button();
            this.btnDisconnect = new System.Windows.Forms.Button();
            this.btnLogout = new System.Windows.Forms.Button();
            this.cbACCOUNT = new System.Windows.Forms.ComboBox();
            this.label3 = new System.Windows.Forms.Label();
            this.StockGB = new System.Windows.Forms.GroupBox();
            this.STKCheckPreOrder = new System.Windows.Forms.CheckBox();
            this.btnStkCancelOrder = new System.Windows.Forms.Button();
            this.STKCheckForceQuery = new System.Windows.Forms.CheckBox();
            this.STKAccount = new System.Windows.Forms.ComboBox();
            this.txtPrice = new System.Windows.Forms.TextBox();
            this.label10 = new System.Windows.Forms.Label();
            this.txtQMatch = new System.Windows.Forms.TextBox();
            this.label9 = new System.Windows.Forms.Label();
            this.txtQCurrent = new System.Windows.Forms.TextBox();
            this.label8 = new System.Windows.Forms.Label();
            this.txtOrderNo = new System.Windows.Forms.TextBox();
            this.label7 = new System.Windows.Forms.Label();
            this.txtOID = new System.Windows.Forms.TextBox();
            this.label6 = new System.Windows.Forms.Label();
            this.txtQty = new System.Windows.Forms.TextBox();
            this.label5 = new System.Windows.Forms.Label();
            this.txtStockID = new System.Windows.Forms.TextBox();
            this.label4 = new System.Windows.Forms.Label();
            this.btnStkQryPosition = new System.Windows.Forms.Button();
            this.btnStkQryMatch = new System.Windows.Forms.Button();
            this.btnStkModifyOrder = new System.Windows.Forms.Button();
            this.TFXGB = new System.Windows.Forms.GroupBox();
            this.TFXCheckPreOrder = new System.Windows.Forms.CheckBox();
            this.btnTFXCancelOrder = new System.Windows.Forms.Button();
            this.cbTFXType = new System.Windows.Forms.ComboBox();
            this.TFXCheckForceQuery = new System.Windows.Forms.CheckBox();
            this.TFXAccount = new System.Windows.Forms.ComboBox();
            this.txtTFXPrice = new System.Windows.Forms.TextBox();
            this.label11 = new System.Windows.Forms.Label();
            this.txtTFXQMatch = new System.Windows.Forms.TextBox();
            this.label12 = new System.Windows.Forms.Label();
            this.txtTFXQCurrent = new System.Windows.Forms.TextBox();
            this.label13 = new System.Windows.Forms.Label();
            this.txtTFXOrderNo = new System.Windows.Forms.TextBox();
            this.label14 = new System.Windows.Forms.Label();
            this.txtTFXOID = new System.Windows.Forms.TextBox();
            this.label15 = new System.Windows.Forms.Label();
            this.txtTFXQty = new System.Windows.Forms.TextBox();
            this.label16 = new System.Windows.Forms.Label();
            this.txtTFXTradeID = new System.Windows.Forms.TextBox();
            this.label17 = new System.Windows.Forms.Label();
            this.btnTFXQryOI = new System.Windows.Forms.Button();
            this.btnTFXQryMatch = new System.Windows.Forms.Button();
            this.btnTFXModifyOrder = new System.Windows.Forms.Button();
            this.btnTFXQryOrder = new System.Windows.Forms.Button();
            this.btnTFXNewOrder = new System.Windows.Forms.Button();
            this.groupBox1 = new System.Windows.Forms.GroupBox();
            this.checkForceQuery = new System.Windows.Forms.CheckBox();
            this.HKAccount = new System.Windows.Forms.ComboBox();
            this.txtHKPrice = new System.Windows.Forms.TextBox();
            this.label18 = new System.Windows.Forms.Label();
            this.txtHKAfterQty = new System.Windows.Forms.TextBox();
            this.labHKAQty = new System.Windows.Forms.Label();
            this.txtHKOID = new System.Windows.Forms.TextBox();
            this.label22 = new System.Windows.Forms.Label();
            this.txtHKQty = new System.Windows.Forms.TextBox();
            this.label23 = new System.Windows.Forms.Label();
            this.txtHKStockID = new System.Windows.Forms.TextBox();
            this.label24 = new System.Windows.Forms.Label();
            this.btnHKQryPosition = new System.Windows.Forms.Button();
            this.btnHKQryMatch = new System.Windows.Forms.Button();
            this.btnHKModifyOrder = new System.Windows.Forms.Button();
            this.btnHKQryOrder = new System.Windows.Forms.Button();
            this.btnHKNewOrder = new System.Windows.Forms.Button();
            this.txtConnStatus = new System.Windows.Forms.TextBox();
            this.label19 = new System.Windows.Forms.Label();
            this.btnClearResult = new System.Windows.Forms.Button();
            this.txtResult = new System.Windows.Forms.TextBox();
            this.btnClearMSN = new System.Windows.Forms.Button();
            this.label20 = new System.Windows.Forms.Label();
            this.txtMSN = new System.Windows.Forms.TextBox();
            this.GroupMIXQuery = new System.Windows.Forms.GroupBox();
            this.btnMixQuery = new System.Windows.Forms.Button();
            this.txtParam = new System.Windows.Forms.TextBox();
            this.label21 = new System.Windows.Forms.Label();
            this.txtAPI = new System.Windows.Forms.TextBox();
            this.label25 = new System.Windows.Forms.Label();
            this.ALLAccount = new System.Windows.Forms.ComboBox();
            this.chkTFXPsw = new System.Windows.Forms.CheckBox();
            this.cboCond = new System.Windows.Forms.ComboBox();
            this.StockGB.SuspendLayout();
            this.TFXGB.SuspendLayout();
            this.groupBox1.SuspendLayout();
            this.GroupMIXQuery.SuspendLayout();
            this.SuspendLayout();
            // 
            // label1
            // 
            this.label1.AutoSize = true;
            this.label1.Location = new System.Drawing.Point(9, 7);
            this.label1.Name = "label1";
            this.label1.Size = new System.Drawing.Size(44, 12);
            this.label1.TabIndex = 0;
            this.label1.Text = "身份證:";
            // 
            // txtUID
            // 
            this.txtUID.Location = new System.Drawing.Point(64, 5);
            this.txtUID.Name = "txtUID";
            this.txtUID.Size = new System.Drawing.Size(103, 22);
            this.txtUID.TabIndex = 1;
            // 
            // txtPwd
            // 
            this.txtPwd.Location = new System.Drawing.Point(64, 31);
            this.txtPwd.Name = "txtPwd";
            this.txtPwd.PasswordChar = '*';
            this.txtPwd.Size = new System.Drawing.Size(103, 22);
            this.txtPwd.TabIndex = 3;
            // 
            // label2
            // 
            this.label2.AutoSize = true;
            this.label2.Location = new System.Drawing.Point(9, 33);
            this.label2.Name = "label2";
            this.label2.Size = new System.Drawing.Size(32, 12);
            this.label2.TabIndex = 2;
            this.label2.Text = "密碼:";
            // 
            // btnLogin
            // 
            this.btnLogin.Location = new System.Drawing.Point(178, 5);
            this.btnLogin.Name = "btnLogin";
            this.btnLogin.Size = new System.Drawing.Size(61, 21);
            this.btnLogin.TabIndex = 4;
            this.btnLogin.Text = "登入";
            this.btnLogin.UseVisualStyleBackColor = true;
            this.btnLogin.Click += new System.EventHandler(this.btnLogin_Click);
            // 
            // btnStkNewOrder
            // 
            this.btnStkNewOrder.Location = new System.Drawing.Point(10, 70);
            this.btnStkNewOrder.Name = "btnStkNewOrder";
            this.btnStkNewOrder.Size = new System.Drawing.Size(54, 21);
            this.btnStkNewOrder.TabIndex = 5;
            this.btnStkNewOrder.Text = "新單";
            this.btnStkNewOrder.UseVisualStyleBackColor = true;
            this.btnStkNewOrder.Click += new System.EventHandler(this.btnStkNewOrder_Click);
            // 
            // btnStkQryOrder
            // 
            this.btnStkQryOrder.Location = new System.Drawing.Point(189, 70);
            this.btnStkQryOrder.Name = "btnStkQryOrder";
            this.btnStkQryOrder.Size = new System.Drawing.Size(66, 21);
            this.btnStkQryOrder.TabIndex = 6;
            this.btnStkQryOrder.Text = "委託查詢";
            this.btnStkQryOrder.UseVisualStyleBackColor = true;
            this.btnStkQryOrder.Click += new System.EventHandler(this.btnStkQryOrder_Click);
            // 
            // btnConnect
            // 
            this.btnConnect.Location = new System.Drawing.Point(245, 5);
            this.btnConnect.Name = "btnConnect";
            this.btnConnect.Size = new System.Drawing.Size(61, 21);
            this.btnConnect.TabIndex = 7;
            this.btnConnect.Text = "連線";
            this.btnConnect.UseVisualStyleBackColor = true;
            this.btnConnect.Click += new System.EventHandler(this.btnConnect_Click);
            // 
            // btnDisconnect
            // 
            this.btnDisconnect.Location = new System.Drawing.Point(312, 5);
            this.btnDisconnect.Name = "btnDisconnect";
            this.btnDisconnect.Size = new System.Drawing.Size(61, 21);
            this.btnDisconnect.TabIndex = 8;
            this.btnDisconnect.Text = "斷線";
            this.btnDisconnect.UseVisualStyleBackColor = true;
            this.btnDisconnect.Click += new System.EventHandler(this.btnDisconnect_Click);
            // 
            // btnLogout
            // 
            this.btnLogout.Location = new System.Drawing.Point(379, 5);
            this.btnLogout.Name = "btnLogout";
            this.btnLogout.Size = new System.Drawing.Size(61, 21);
            this.btnLogout.TabIndex = 9;
            this.btnLogout.Text = "登出";
            this.btnLogout.UseVisualStyleBackColor = true;
            this.btnLogout.Click += new System.EventHandler(this.btnLogout_Click);
            // 
            // cbACCOUNT
            // 
            this.cbACCOUNT.FormattingEnabled = true;
            this.cbACCOUNT.Location = new System.Drawing.Point(64, 57);
            this.cbACCOUNT.Margin = new System.Windows.Forms.Padding(2);
            this.cbACCOUNT.Name = "cbACCOUNT";
            this.cbACCOUNT.Size = new System.Drawing.Size(176, 20);
            this.cbACCOUNT.TabIndex = 10;
            // 
            // label3
            // 
            this.label3.AutoSize = true;
            this.label3.Location = new System.Drawing.Point(9, 59);
            this.label3.Name = "label3";
            this.label3.Size = new System.Drawing.Size(32, 12);
            this.label3.TabIndex = 11;
            this.label3.Text = "帳號:";
            // 
            // StockGB
            // 
            this.StockGB.Controls.Add(this.cboCond);
            this.StockGB.Controls.Add(this.STKCheckPreOrder);
            this.StockGB.Controls.Add(this.btnStkCancelOrder);
            this.StockGB.Controls.Add(this.STKCheckForceQuery);
            this.StockGB.Controls.Add(this.STKAccount);
            this.StockGB.Controls.Add(this.txtPrice);
            this.StockGB.Controls.Add(this.label10);
            this.StockGB.Controls.Add(this.txtQMatch);
            this.StockGB.Controls.Add(this.label9);
            this.StockGB.Controls.Add(this.txtQCurrent);
            this.StockGB.Controls.Add(this.label8);
            this.StockGB.Controls.Add(this.txtOrderNo);
            this.StockGB.Controls.Add(this.label7);
            this.StockGB.Controls.Add(this.txtOID);
            this.StockGB.Controls.Add(this.label6);
            this.StockGB.Controls.Add(this.txtQty);
            this.StockGB.Controls.Add(this.label5);
            this.StockGB.Controls.Add(this.txtStockID);
            this.StockGB.Controls.Add(this.label4);
            this.StockGB.Controls.Add(this.btnStkQryPosition);
            this.StockGB.Controls.Add(this.btnStkQryMatch);
            this.StockGB.Controls.Add(this.btnStkModifyOrder);
            this.StockGB.Controls.Add(this.btnStkQryOrder);
            this.StockGB.Controls.Add(this.btnStkNewOrder);
            this.StockGB.Location = new System.Drawing.Point(10, 82);
            this.StockGB.Margin = new System.Windows.Forms.Padding(2);
            this.StockGB.Name = "StockGB";
            this.StockGB.Padding = new System.Windows.Forms.Padding(2);
            this.StockGB.Size = new System.Drawing.Size(485, 100);
            this.StockGB.TabIndex = 12;
            this.StockGB.TabStop = false;
            this.StockGB.Text = "證券";
            // 
            // STKCheckPreOrder
            // 
            this.STKCheckPreOrder.AutoSize = true;
            this.STKCheckPreOrder.Location = new System.Drawing.Point(414, 17);
            this.STKCheckPreOrder.Name = "STKCheckPreOrder";
            this.STKCheckPreOrder.Size = new System.Drawing.Size(66, 16);
            this.STKCheckPreOrder.TabIndex = 29;
            this.STKCheckPreOrder.Text = "PreOrder";
            this.STKCheckPreOrder.UseVisualStyleBackColor = true;
            // 
            // btnStkCancelOrder
            // 
            this.btnStkCancelOrder.Location = new System.Drawing.Point(129, 70);
            this.btnStkCancelOrder.Name = "btnStkCancelOrder";
            this.btnStkCancelOrder.Size = new System.Drawing.Size(54, 21);
            this.btnStkCancelOrder.TabIndex = 28;
            this.btnStkCancelOrder.Text = "刪單";
            this.btnStkCancelOrder.UseVisualStyleBackColor = true;
            this.btnStkCancelOrder.Click += new System.EventHandler(this.btnStkCancelOrder_Click);
            // 
            // STKCheckForceQuery
            // 
            this.STKCheckForceQuery.AutoSize = true;
            this.STKCheckForceQuery.Location = new System.Drawing.Point(406, 43);
            this.STKCheckForceQuery.Name = "STKCheckForceQuery";
            this.STKCheckForceQuery.Size = new System.Drawing.Size(79, 16);
            this.STKCheckForceQuery.TabIndex = 27;
            this.STKCheckForceQuery.Text = "ForceQuery";
            this.STKCheckForceQuery.UseVisualStyleBackColor = true;
            // 
            // STKAccount
            // 
            this.STKAccount.FormattingEnabled = true;
            this.STKAccount.Location = new System.Drawing.Point(9, 14);
            this.STKAccount.Margin = new System.Windows.Forms.Padding(2);
            this.STKAccount.Name = "STKAccount";
            this.STKAccount.Size = new System.Drawing.Size(122, 20);
            this.STKAccount.TabIndex = 14;
            // 
            // txtPrice
            // 
            this.txtPrice.Location = new System.Drawing.Point(304, 14);
            this.txtPrice.Name = "txtPrice";
            this.txtPrice.Size = new System.Drawing.Size(36, 22);
            this.txtPrice.TabIndex = 25;
            this.txtPrice.Text = "87.6";
            // 
            // label10
            // 
            this.label10.AutoSize = true;
            this.label10.Location = new System.Drawing.Point(278, 17);
            this.label10.Name = "label10";
            this.label10.Size = new System.Drawing.Size(29, 12);
            this.label10.TabIndex = 24;
            this.label10.Text = "價格";
            // 
            // txtQMatch
            // 
            this.txtQMatch.Location = new System.Drawing.Point(294, 42);
            this.txtQMatch.Name = "txtQMatch";
            this.txtQMatch.Size = new System.Drawing.Size(36, 22);
            this.txtQMatch.TabIndex = 23;
            // 
            // label9
            // 
            this.label9.AutoSize = true;
            this.label9.Location = new System.Drawing.Point(256, 44);
            this.label9.Name = "label9";
            this.label9.Size = new System.Drawing.Size(42, 12);
            this.label9.TabIndex = 22;
            this.label9.Text = "QMatch";
            // 
            // txtQCurrent
            // 
            this.txtQCurrent.Location = new System.Drawing.Point(214, 42);
            this.txtQCurrent.Name = "txtQCurrent";
            this.txtQCurrent.Size = new System.Drawing.Size(37, 22);
            this.txtQCurrent.TabIndex = 21;
            // 
            // label8
            // 
            this.label8.AutoSize = true;
            this.label8.Location = new System.Drawing.Point(168, 44);
            this.label8.Name = "label8";
            this.label8.Size = new System.Drawing.Size(49, 12);
            this.label8.TabIndex = 20;
            this.label8.Text = "QCurrent";
            // 
            // txtOrderNo
            // 
            this.txtOrderNo.Location = new System.Drawing.Point(119, 42);
            this.txtOrderNo.Name = "txtOrderNo";
            this.txtOrderNo.Size = new System.Drawing.Size(44, 22);
            this.txtOrderNo.TabIndex = 19;
            // 
            // label7
            // 
            this.label7.AutoSize = true;
            this.label7.Location = new System.Drawing.Point(78, 44);
            this.label7.Name = "label7";
            this.label7.Size = new System.Drawing.Size(46, 12);
            this.label7.TabIndex = 18;
            this.label7.Text = "OrderNo";
            // 
            // txtOID
            // 
            this.txtOID.Location = new System.Drawing.Point(29, 42);
            this.txtOID.Name = "txtOID";
            this.txtOID.Size = new System.Drawing.Size(44, 22);
            this.txtOID.TabIndex = 17;
            // 
            // label6
            // 
            this.label6.AutoSize = true;
            this.label6.Location = new System.Drawing.Point(8, 44);
            this.label6.Name = "label6";
            this.label6.Size = new System.Drawing.Size(25, 12);
            this.label6.TabIndex = 16;
            this.label6.Text = "OID";
            // 
            // txtQty
            // 
            this.txtQty.Location = new System.Drawing.Point(256, 14);
            this.txtQty.Name = "txtQty";
            this.txtQty.Size = new System.Drawing.Size(16, 22);
            this.txtQty.TabIndex = 15;
            this.txtQty.Text = "1";
            // 
            // label5
            // 
            this.label5.AutoSize = true;
            this.label5.Location = new System.Drawing.Point(230, 17);
            this.label5.Name = "label5";
            this.label5.Size = new System.Drawing.Size(29, 12);
            this.label5.TabIndex = 14;
            this.label5.Text = "數量";
            // 
            // txtStockID
            // 
            this.txtStockID.Location = new System.Drawing.Point(179, 14);
            this.txtStockID.Name = "txtStockID";
            this.txtStockID.Size = new System.Drawing.Size(48, 22);
            this.txtStockID.TabIndex = 13;
            this.txtStockID.Text = "0050";
            // 
            // label4
            // 
            this.label4.AutoSize = true;
            this.label4.Location = new System.Drawing.Point(130, 17);
            this.label4.Name = "label4";
            this.label4.Size = new System.Drawing.Size(53, 12);
            this.label4.TabIndex = 13;
            this.label4.Text = "商品代號";
            // 
            // btnStkQryPosition
            // 
            this.btnStkQryPosition.Location = new System.Drawing.Point(333, 70);
            this.btnStkQryPosition.Name = "btnStkQryPosition";
            this.btnStkQryPosition.Size = new System.Drawing.Size(66, 21);
            this.btnStkQryPosition.TabIndex = 9;
            this.btnStkQryPosition.Text = "庫存查詢";
            this.btnStkQryPosition.UseVisualStyleBackColor = true;
            this.btnStkQryPosition.Click += new System.EventHandler(this.btnStkQryPosition_Click);
            // 
            // btnStkQryMatch
            // 
            this.btnStkQryMatch.Location = new System.Drawing.Point(261, 70);
            this.btnStkQryMatch.Name = "btnStkQryMatch";
            this.btnStkQryMatch.Size = new System.Drawing.Size(66, 21);
            this.btnStkQryMatch.TabIndex = 8;
            this.btnStkQryMatch.Text = "成交查詢";
            this.btnStkQryMatch.UseVisualStyleBackColor = true;
            this.btnStkQryMatch.Click += new System.EventHandler(this.btnStkQryMatch_Click);
            // 
            // btnStkModifyOrder
            // 
            this.btnStkModifyOrder.Location = new System.Drawing.Point(70, 70);
            this.btnStkModifyOrder.Name = "btnStkModifyOrder";
            this.btnStkModifyOrder.Size = new System.Drawing.Size(54, 21);
            this.btnStkModifyOrder.TabIndex = 7;
            this.btnStkModifyOrder.Text = "改單";
            this.btnStkModifyOrder.UseVisualStyleBackColor = true;
            this.btnStkModifyOrder.Click += new System.EventHandler(this.btnStkModifyOrder_Click);
            // 
            // TFXGB
            // 
            this.TFXGB.Controls.Add(this.TFXCheckPreOrder);
            this.TFXGB.Controls.Add(this.btnTFXCancelOrder);
            this.TFXGB.Controls.Add(this.cbTFXType);
            this.TFXGB.Controls.Add(this.TFXCheckForceQuery);
            this.TFXGB.Controls.Add(this.TFXAccount);
            this.TFXGB.Controls.Add(this.txtTFXPrice);
            this.TFXGB.Controls.Add(this.label11);
            this.TFXGB.Controls.Add(this.txtTFXQMatch);
            this.TFXGB.Controls.Add(this.label12);
            this.TFXGB.Controls.Add(this.txtTFXQCurrent);
            this.TFXGB.Controls.Add(this.label13);
            this.TFXGB.Controls.Add(this.txtTFXOrderNo);
            this.TFXGB.Controls.Add(this.label14);
            this.TFXGB.Controls.Add(this.txtTFXOID);
            this.TFXGB.Controls.Add(this.label15);
            this.TFXGB.Controls.Add(this.txtTFXQty);
            this.TFXGB.Controls.Add(this.label16);
            this.TFXGB.Controls.Add(this.txtTFXTradeID);
            this.TFXGB.Controls.Add(this.label17);
            this.TFXGB.Controls.Add(this.btnTFXQryOI);
            this.TFXGB.Controls.Add(this.btnTFXQryMatch);
            this.TFXGB.Controls.Add(this.btnTFXModifyOrder);
            this.TFXGB.Controls.Add(this.btnTFXQryOrder);
            this.TFXGB.Controls.Add(this.btnTFXNewOrder);
            this.TFXGB.Location = new System.Drawing.Point(11, 184);
            this.TFXGB.Margin = new System.Windows.Forms.Padding(2);
            this.TFXGB.Name = "TFXGB";
            this.TFXGB.Padding = new System.Windows.Forms.Padding(2);
            this.TFXGB.Size = new System.Drawing.Size(428, 97);
            this.TFXGB.TabIndex = 13;
            this.TFXGB.TabStop = false;
            this.TFXGB.Text = "期權";
            // 
            // TFXCheckPreOrder
            // 
            this.TFXCheckPreOrder.AutoSize = true;
            this.TFXCheckPreOrder.Location = new System.Drawing.Point(368, 43);
            this.TFXCheckPreOrder.Name = "TFXCheckPreOrder";
            this.TFXCheckPreOrder.Size = new System.Drawing.Size(66, 16);
            this.TFXCheckPreOrder.TabIndex = 30;
            this.TFXCheckPreOrder.Text = "PreOrder";
            this.TFXCheckPreOrder.UseVisualStyleBackColor = true;
            // 
            // btnTFXCancelOrder
            // 
            this.btnTFXCancelOrder.Location = new System.Drawing.Point(128, 68);
            this.btnTFXCancelOrder.Name = "btnTFXCancelOrder";
            this.btnTFXCancelOrder.Size = new System.Drawing.Size(50, 21);
            this.btnTFXCancelOrder.TabIndex = 29;
            this.btnTFXCancelOrder.Text = "刪單";
            this.btnTFXCancelOrder.UseVisualStyleBackColor = true;
            this.btnTFXCancelOrder.Click += new System.EventHandler(this.btnTFXCancelOrder_Click);
            // 
            // cbTFXType
            // 
            this.cbTFXType.FormattingEnabled = true;
            this.cbTFXType.Items.AddRange(new object[] {
            "期貨",
            "權證"});
            this.cbTFXType.Location = new System.Drawing.Point(134, 15);
            this.cbTFXType.Margin = new System.Windows.Forms.Padding(2);
            this.cbTFXType.Name = "cbTFXType";
            this.cbTFXType.Size = new System.Drawing.Size(45, 20);
            this.cbTFXType.TabIndex = 28;
            this.cbTFXType.Text = "期貨";
            // 
            // TFXCheckForceQuery
            // 
            this.TFXCheckForceQuery.AutoSize = true;
            this.TFXCheckForceQuery.Location = new System.Drawing.Point(300, 43);
            this.TFXCheckForceQuery.Name = "TFXCheckForceQuery";
            this.TFXCheckForceQuery.Size = new System.Drawing.Size(79, 16);
            this.TFXCheckForceQuery.TabIndex = 27;
            this.TFXCheckForceQuery.Text = "ForceQuery";
            this.TFXCheckForceQuery.UseVisualStyleBackColor = true;
            // 
            // TFXAccount
            // 
            this.TFXAccount.FormattingEnabled = true;
            this.TFXAccount.Location = new System.Drawing.Point(9, 15);
            this.TFXAccount.Margin = new System.Windows.Forms.Padding(2);
            this.TFXAccount.Name = "TFXAccount";
            this.TFXAccount.Size = new System.Drawing.Size(122, 20);
            this.TFXAccount.TabIndex = 26;
            // 
            // txtTFXPrice
            // 
            this.txtTFXPrice.Location = new System.Drawing.Point(352, 15);
            this.txtTFXPrice.Name = "txtTFXPrice";
            this.txtTFXPrice.Size = new System.Drawing.Size(36, 22);
            this.txtTFXPrice.TabIndex = 25;
            this.txtTFXPrice.Text = "0";
            // 
            // label11
            // 
            this.label11.AutoSize = true;
            this.label11.Location = new System.Drawing.Point(327, 18);
            this.label11.Name = "label11";
            this.label11.Size = new System.Drawing.Size(29, 12);
            this.label11.TabIndex = 24;
            this.label11.Text = "價格";
            // 
            // txtTFXQMatch
            // 
            this.txtTFXQMatch.Location = new System.Drawing.Point(272, 42);
            this.txtTFXQMatch.Name = "txtTFXQMatch";
            this.txtTFXQMatch.Size = new System.Drawing.Size(23, 22);
            this.txtTFXQMatch.TabIndex = 23;
            // 
            // label12
            // 
            this.label12.AutoSize = true;
            this.label12.Location = new System.Drawing.Point(234, 44);
            this.label12.Name = "label12";
            this.label12.Size = new System.Drawing.Size(42, 12);
            this.label12.TabIndex = 22;
            this.label12.Text = "QMatch";
            // 
            // txtTFXQCurrent
            // 
            this.txtTFXQCurrent.Location = new System.Drawing.Point(214, 42);
            this.txtTFXQCurrent.Name = "txtTFXQCurrent";
            this.txtTFXQCurrent.Size = new System.Drawing.Size(20, 22);
            this.txtTFXQCurrent.TabIndex = 21;
            // 
            // label13
            // 
            this.label13.AutoSize = true;
            this.label13.Location = new System.Drawing.Point(168, 44);
            this.label13.Name = "label13";
            this.label13.Size = new System.Drawing.Size(49, 12);
            this.label13.TabIndex = 20;
            this.label13.Text = "QCurrent";
            // 
            // txtTFXOrderNo
            // 
            this.txtTFXOrderNo.Location = new System.Drawing.Point(119, 42);
            this.txtTFXOrderNo.Name = "txtTFXOrderNo";
            this.txtTFXOrderNo.Size = new System.Drawing.Size(44, 22);
            this.txtTFXOrderNo.TabIndex = 19;
            // 
            // label14
            // 
            this.label14.AutoSize = true;
            this.label14.Location = new System.Drawing.Point(78, 44);
            this.label14.Name = "label14";
            this.label14.Size = new System.Drawing.Size(46, 12);
            this.label14.TabIndex = 18;
            this.label14.Text = "OrderNo";
            // 
            // txtTFXOID
            // 
            this.txtTFXOID.Location = new System.Drawing.Point(29, 42);
            this.txtTFXOID.Name = "txtTFXOID";
            this.txtTFXOID.Size = new System.Drawing.Size(44, 22);
            this.txtTFXOID.TabIndex = 17;
            // 
            // label15
            // 
            this.label15.AutoSize = true;
            this.label15.Location = new System.Drawing.Point(8, 44);
            this.label15.Name = "label15";
            this.label15.Size = new System.Drawing.Size(25, 12);
            this.label15.TabIndex = 16;
            this.label15.Text = "OID";
            // 
            // txtTFXQty
            // 
            this.txtTFXQty.Location = new System.Drawing.Point(306, 15);
            this.txtTFXQty.Name = "txtTFXQty";
            this.txtTFXQty.Size = new System.Drawing.Size(16, 22);
            this.txtTFXQty.TabIndex = 15;
            this.txtTFXQty.Text = "1";
            // 
            // label16
            // 
            this.label16.AutoSize = true;
            this.label16.Location = new System.Drawing.Point(280, 18);
            this.label16.Name = "label16";
            this.label16.Size = new System.Drawing.Size(29, 12);
            this.label16.TabIndex = 14;
            this.label16.Text = "數量";
            // 
            // txtTFXTradeID
            // 
            this.txtTFXTradeID.Location = new System.Drawing.Point(232, 15);
            this.txtTFXTradeID.Name = "txtTFXTradeID";
            this.txtTFXTradeID.Size = new System.Drawing.Size(48, 22);
            this.txtTFXTradeID.TabIndex = 13;
            // 
            // label17
            // 
            this.label17.AutoSize = true;
            this.label17.Location = new System.Drawing.Point(182, 18);
            this.label17.Name = "label17";
            this.label17.Size = new System.Drawing.Size(53, 12);
            this.label17.TabIndex = 13;
            this.label17.Text = "商品代號";
            // 
            // btnTFXQryOI
            // 
            this.btnTFXQryOI.Location = new System.Drawing.Point(326, 68);
            this.btnTFXQryOI.Name = "btnTFXQryOI";
            this.btnTFXQryOI.Size = new System.Drawing.Size(71, 21);
            this.btnTFXQryOI.TabIndex = 9;
            this.btnTFXQryOI.Text = "未平倉查詢";
            this.btnTFXQryOI.UseVisualStyleBackColor = true;
            this.btnTFXQryOI.Click += new System.EventHandler(this.btnTFXQryOI_Click);
            // 
            // btnTFXQryMatch
            // 
            this.btnTFXQryMatch.Location = new System.Drawing.Point(257, 68);
            this.btnTFXQryMatch.Name = "btnTFXQryMatch";
            this.btnTFXQryMatch.Size = new System.Drawing.Size(62, 21);
            this.btnTFXQryMatch.TabIndex = 8;
            this.btnTFXQryMatch.Text = "成交查詢";
            this.btnTFXQryMatch.UseVisualStyleBackColor = true;
            this.btnTFXQryMatch.Click += new System.EventHandler(this.btnTFXQryMatch_Click);
            // 
            // btnTFXModifyOrder
            // 
            this.btnTFXModifyOrder.Location = new System.Drawing.Point(70, 68);
            this.btnTFXModifyOrder.Name = "btnTFXModifyOrder";
            this.btnTFXModifyOrder.Size = new System.Drawing.Size(50, 21);
            this.btnTFXModifyOrder.TabIndex = 7;
            this.btnTFXModifyOrder.Text = "改單";
            this.btnTFXModifyOrder.UseVisualStyleBackColor = true;
            this.btnTFXModifyOrder.Click += new System.EventHandler(this.btnTFXModifyOrder_Click);
            // 
            // btnTFXQryOrder
            // 
            this.btnTFXQryOrder.Location = new System.Drawing.Point(188, 68);
            this.btnTFXQryOrder.Name = "btnTFXQryOrder";
            this.btnTFXQryOrder.Size = new System.Drawing.Size(62, 21);
            this.btnTFXQryOrder.TabIndex = 6;
            this.btnTFXQryOrder.Text = "委託查詢";
            this.btnTFXQryOrder.UseVisualStyleBackColor = true;
            this.btnTFXQryOrder.Click += new System.EventHandler(this.btnTFXQryOrder_Click);
            // 
            // btnTFXNewOrder
            // 
            this.btnTFXNewOrder.Location = new System.Drawing.Point(9, 68);
            this.btnTFXNewOrder.Name = "btnTFXNewOrder";
            this.btnTFXNewOrder.Size = new System.Drawing.Size(54, 21);
            this.btnTFXNewOrder.TabIndex = 5;
            this.btnTFXNewOrder.Text = "新單";
            this.btnTFXNewOrder.UseVisualStyleBackColor = true;
            this.btnTFXNewOrder.Click += new System.EventHandler(this.btnTFXNewOrder_Click);
            // 
            // groupBox1
            // 
            this.groupBox1.Controls.Add(this.checkForceQuery);
            this.groupBox1.Controls.Add(this.HKAccount);
            this.groupBox1.Controls.Add(this.txtHKPrice);
            this.groupBox1.Controls.Add(this.label18);
            this.groupBox1.Controls.Add(this.txtHKAfterQty);
            this.groupBox1.Controls.Add(this.labHKAQty);
            this.groupBox1.Controls.Add(this.txtHKOID);
            this.groupBox1.Controls.Add(this.label22);
            this.groupBox1.Controls.Add(this.txtHKQty);
            this.groupBox1.Controls.Add(this.label23);
            this.groupBox1.Controls.Add(this.txtHKStockID);
            this.groupBox1.Controls.Add(this.label24);
            this.groupBox1.Controls.Add(this.btnHKQryPosition);
            this.groupBox1.Controls.Add(this.btnHKQryMatch);
            this.groupBox1.Controls.Add(this.btnHKModifyOrder);
            this.groupBox1.Controls.Add(this.btnHKQryOrder);
            this.groupBox1.Controls.Add(this.btnHKNewOrder);
            this.groupBox1.Location = new System.Drawing.Point(10, 285);
            this.groupBox1.Margin = new System.Windows.Forms.Padding(2);
            this.groupBox1.Name = "groupBox1";
            this.groupBox1.Padding = new System.Windows.Forms.Padding(2);
            this.groupBox1.Size = new System.Drawing.Size(428, 97);
            this.groupBox1.TabIndex = 14;
            this.groupBox1.TabStop = false;
            this.groupBox1.Text = "複委託";
            // 
            // checkForceQuery
            // 
            this.checkForceQuery.AutoSize = true;
            this.checkForceQuery.Location = new System.Drawing.Point(214, 46);
            this.checkForceQuery.Name = "checkForceQuery";
            this.checkForceQuery.Size = new System.Drawing.Size(79, 16);
            this.checkForceQuery.TabIndex = 26;
            this.checkForceQuery.Text = "ForceQuery";
            this.checkForceQuery.UseVisualStyleBackColor = true;
            // 
            // HKAccount
            // 
            this.HKAccount.FormattingEnabled = true;
            this.HKAccount.Location = new System.Drawing.Point(9, 14);
            this.HKAccount.Margin = new System.Windows.Forms.Padding(2);
            this.HKAccount.Name = "HKAccount";
            this.HKAccount.Size = new System.Drawing.Size(122, 20);
            this.HKAccount.TabIndex = 14;
            // 
            // txtHKPrice
            // 
            this.txtHKPrice.Location = new System.Drawing.Point(359, 14);
            this.txtHKPrice.Name = "txtHKPrice";
            this.txtHKPrice.Size = new System.Drawing.Size(59, 22);
            this.txtHKPrice.TabIndex = 25;
            // 
            // label18
            // 
            this.label18.AutoSize = true;
            this.label18.Location = new System.Drawing.Point(333, 17);
            this.label18.Name = "label18";
            this.label18.Size = new System.Drawing.Size(29, 12);
            this.label18.TabIndex = 24;
            this.label18.Text = "價格";
            // 
            // txtHKAfterQty
            // 
            this.txtHKAfterQty.Location = new System.Drawing.Point(151, 42);
            this.txtHKAfterQty.Name = "txtHKAfterQty";
            this.txtHKAfterQty.Size = new System.Drawing.Size(49, 22);
            this.txtHKAfterQty.TabIndex = 21;
            // 
            // labHKAQty
            // 
            this.labHKAQty.AutoSize = true;
            this.labHKAQty.Location = new System.Drawing.Point(105, 46);
            this.labHKAQty.Name = "labHKAQty";
            this.labHKAQty.Size = new System.Drawing.Size(46, 12);
            this.labHKAQty.TabIndex = 20;
            this.labHKAQty.Text = "AfterQty";
            // 
            // txtHKOID
            // 
            this.txtHKOID.Location = new System.Drawing.Point(29, 42);
            this.txtHKOID.Name = "txtHKOID";
            this.txtHKOID.Size = new System.Drawing.Size(71, 22);
            this.txtHKOID.TabIndex = 17;
            // 
            // label22
            // 
            this.label22.AutoSize = true;
            this.label22.Location = new System.Drawing.Point(8, 47);
            this.label22.Name = "label22";
            this.label22.Size = new System.Drawing.Size(25, 12);
            this.label22.TabIndex = 16;
            this.label22.Text = "OID";
            // 
            // txtHKQty
            // 
            this.txtHKQty.Location = new System.Drawing.Point(278, 14);
            this.txtHKQty.Name = "txtHKQty";
            this.txtHKQty.Size = new System.Drawing.Size(49, 22);
            this.txtHKQty.TabIndex = 15;
            this.txtHKQty.Text = "1";
            // 
            // label23
            // 
            this.label23.AutoSize = true;
            this.label23.Location = new System.Drawing.Point(252, 17);
            this.label23.Name = "label23";
            this.label23.Size = new System.Drawing.Size(29, 12);
            this.label23.TabIndex = 14;
            this.label23.Text = "數量";
            // 
            // txtHKStockID
            // 
            this.txtHKStockID.Location = new System.Drawing.Point(179, 14);
            this.txtHKStockID.Name = "txtHKStockID";
            this.txtHKStockID.Size = new System.Drawing.Size(67, 22);
            this.txtHKStockID.TabIndex = 13;
            // 
            // label24
            // 
            this.label24.AutoSize = true;
            this.label24.Location = new System.Drawing.Point(130, 17);
            this.label24.Name = "label24";
            this.label24.Size = new System.Drawing.Size(53, 12);
            this.label24.TabIndex = 13;
            this.label24.Text = "商品代號";
            // 
            // btnHKQryPosition
            // 
            this.btnHKQryPosition.Location = new System.Drawing.Point(273, 68);
            this.btnHKQryPosition.Name = "btnHKQryPosition";
            this.btnHKQryPosition.Size = new System.Drawing.Size(66, 21);
            this.btnHKQryPosition.TabIndex = 9;
            this.btnHKQryPosition.Text = "庫存查詢";
            this.btnHKQryPosition.UseVisualStyleBackColor = true;
            this.btnHKQryPosition.Click += new System.EventHandler(this.btnHKQryPosition_Click);
            // 
            // btnHKQryMatch
            // 
            this.btnHKQryMatch.Location = new System.Drawing.Point(201, 68);
            this.btnHKQryMatch.Name = "btnHKQryMatch";
            this.btnHKQryMatch.Size = new System.Drawing.Size(66, 21);
            this.btnHKQryMatch.TabIndex = 8;
            this.btnHKQryMatch.Text = "成交查詢";
            this.btnHKQryMatch.UseVisualStyleBackColor = true;
            this.btnHKQryMatch.Click += new System.EventHandler(this.btnHKQryMatch_Click);
            // 
            // btnHKModifyOrder
            // 
            this.btnHKModifyOrder.Location = new System.Drawing.Point(69, 68);
            this.btnHKModifyOrder.Name = "btnHKModifyOrder";
            this.btnHKModifyOrder.Size = new System.Drawing.Size(54, 21);
            this.btnHKModifyOrder.TabIndex = 7;
            this.btnHKModifyOrder.Text = "刪改";
            this.btnHKModifyOrder.UseVisualStyleBackColor = true;
            this.btnHKModifyOrder.Click += new System.EventHandler(this.btnHKModifyOrder_Click);
            // 
            // btnHKQryOrder
            // 
            this.btnHKQryOrder.Location = new System.Drawing.Point(129, 68);
            this.btnHKQryOrder.Name = "btnHKQryOrder";
            this.btnHKQryOrder.Size = new System.Drawing.Size(66, 21);
            this.btnHKQryOrder.TabIndex = 6;
            this.btnHKQryOrder.Text = "委託查詢";
            this.btnHKQryOrder.UseVisualStyleBackColor = true;
            this.btnHKQryOrder.Click += new System.EventHandler(this.btnHKQryOrder_Click);
            // 
            // btnHKNewOrder
            // 
            this.btnHKNewOrder.Location = new System.Drawing.Point(9, 68);
            this.btnHKNewOrder.Name = "btnHKNewOrder";
            this.btnHKNewOrder.Size = new System.Drawing.Size(54, 21);
            this.btnHKNewOrder.TabIndex = 5;
            this.btnHKNewOrder.Text = "新單";
            this.btnHKNewOrder.UseVisualStyleBackColor = true;
            this.btnHKNewOrder.Click += new System.EventHandler(this.btnHKNewOrder_Click);
            // 
            // txtConnStatus
            // 
            this.txtConnStatus.Enabled = false;
            this.txtConnStatus.Location = new System.Drawing.Point(558, 7);
            this.txtConnStatus.Margin = new System.Windows.Forms.Padding(2);
            this.txtConnStatus.Multiline = true;
            this.txtConnStatus.Name = "txtConnStatus";
            this.txtConnStatus.Size = new System.Drawing.Size(281, 70);
            this.txtConnStatus.TabIndex = 15;
            // 
            // label19
            // 
            this.label19.AutoSize = true;
            this.label19.Location = new System.Drawing.Point(500, 85);
            this.label19.Name = "label19";
            this.label19.Size = new System.Drawing.Size(56, 12);
            this.label19.TabIndex = 16;
            this.label19.Text = "查詢結果:";
            // 
            // btnClearResult
            // 
            this.btnClearResult.Location = new System.Drawing.Point(776, 82);
            this.btnClearResult.Name = "btnClearResult";
            this.btnClearResult.Size = new System.Drawing.Size(61, 21);
            this.btnClearResult.TabIndex = 17;
            this.btnClearResult.Text = "清除";
            this.btnClearResult.UseVisualStyleBackColor = true;
            this.btnClearResult.Click += new System.EventHandler(this.btnClearResult_Click);
            // 
            // txtResult
            // 
            this.txtResult.Location = new System.Drawing.Point(557, 84);
            this.txtResult.Margin = new System.Windows.Forms.Padding(2);
            this.txtResult.Multiline = true;
            this.txtResult.Name = "txtResult";
            this.txtResult.ScrollBars = System.Windows.Forms.ScrollBars.Both;
            this.txtResult.Size = new System.Drawing.Size(281, 139);
            this.txtResult.TabIndex = 18;
            this.txtResult.WordWrap = false;
            // 
            // btnClearMSN
            // 
            this.btnClearMSN.Location = new System.Drawing.Point(776, 275);
            this.btnClearMSN.Name = "btnClearMSN";
            this.btnClearMSN.Size = new System.Drawing.Size(61, 21);
            this.btnClearMSN.TabIndex = 20;
            this.btnClearMSN.Text = "清除";
            this.btnClearMSN.UseVisualStyleBackColor = true;
            this.btnClearMSN.Click += new System.EventHandler(this.btnClearMSN_Click);
            // 
            // label20
            // 
            this.label20.AutoSize = true;
            this.label20.Location = new System.Drawing.Point(501, 236);
            this.label20.Name = "label20";
            this.label20.Size = new System.Drawing.Size(56, 12);
            this.label20.TabIndex = 19;
            this.label20.Text = "查詢結果:";
            // 
            // txtMSN
            // 
            this.txtMSN.Location = new System.Drawing.Point(558, 253);
            this.txtMSN.Margin = new System.Windows.Forms.Padding(2);
            this.txtMSN.Multiline = true;
            this.txtMSN.Name = "txtMSN";
            this.txtMSN.ScrollBars = System.Windows.Forms.ScrollBars.Both;
            this.txtMSN.Size = new System.Drawing.Size(281, 134);
            this.txtMSN.TabIndex = 21;
            this.txtMSN.WordWrap = false;
            // 
            // GroupMIXQuery
            // 
            this.GroupMIXQuery.Controls.Add(this.btnMixQuery);
            this.GroupMIXQuery.Controls.Add(this.txtParam);
            this.GroupMIXQuery.Controls.Add(this.label21);
            this.GroupMIXQuery.Controls.Add(this.txtAPI);
            this.GroupMIXQuery.Controls.Add(this.label25);
            this.GroupMIXQuery.Controls.Add(this.ALLAccount);
            this.GroupMIXQuery.Location = new System.Drawing.Point(10, 385);
            this.GroupMIXQuery.Margin = new System.Windows.Forms.Padding(2);
            this.GroupMIXQuery.Name = "GroupMIXQuery";
            this.GroupMIXQuery.Padding = new System.Windows.Forms.Padding(2);
            this.GroupMIXQuery.Size = new System.Drawing.Size(714, 50);
            this.GroupMIXQuery.TabIndex = 22;
            this.GroupMIXQuery.TabStop = false;
            this.GroupMIXQuery.Text = "MixQuery";
            // 
            // btnMixQuery
            // 
            this.btnMixQuery.Location = new System.Drawing.Point(664, 15);
            this.btnMixQuery.Margin = new System.Windows.Forms.Padding(2);
            this.btnMixQuery.Name = "btnMixQuery";
            this.btnMixQuery.Size = new System.Drawing.Size(40, 24);
            this.btnMixQuery.TabIndex = 26;
            this.btnMixQuery.Text = "查詢";
            this.btnMixQuery.UseVisualStyleBackColor = true;
            this.btnMixQuery.Click += new System.EventHandler(this.btnMixQuery_Click);
            // 
            // txtParam
            // 
            this.txtParam.Location = new System.Drawing.Point(362, 18);
            this.txtParam.Margin = new System.Windows.Forms.Padding(2);
            this.txtParam.Name = "txtParam";
            this.txtParam.Size = new System.Drawing.Size(299, 22);
            this.txtParam.TabIndex = 25;
            // 
            // label21
            // 
            this.label21.AutoSize = true;
            this.label21.Location = new System.Drawing.Point(284, 22);
            this.label21.Margin = new System.Windows.Forms.Padding(2, 0, 2, 0);
            this.label21.Name = "label21";
            this.label21.Size = new System.Drawing.Size(85, 12);
            this.label21.TabIndex = 24;
            this.label21.Text = "MIXQDataParam";
            // 
            // txtAPI
            // 
            this.txtAPI.Location = new System.Drawing.Point(208, 18);
            this.txtAPI.Margin = new System.Windows.Forms.Padding(2);
            this.txtAPI.Name = "txtAPI";
            this.txtAPI.Size = new System.Drawing.Size(65, 22);
            this.txtAPI.TabIndex = 23;
            // 
            // label25
            // 
            this.label25.AutoSize = true;
            this.label25.Location = new System.Drawing.Point(138, 22);
            this.label25.Margin = new System.Windows.Forms.Padding(2, 0, 2, 0);
            this.label25.Name = "label25";
            this.label25.Size = new System.Drawing.Size(74, 12);
            this.label25.TabIndex = 22;
            this.label25.Text = "MIXQDataAPI";
            // 
            // ALLAccount
            // 
            this.ALLAccount.FormattingEnabled = true;
            this.ALLAccount.Location = new System.Drawing.Point(10, 18);
            this.ALLAccount.Margin = new System.Windows.Forms.Padding(2);
            this.ALLAccount.Name = "ALLAccount";
            this.ALLAccount.Size = new System.Drawing.Size(122, 20);
            this.ALLAccount.TabIndex = 15;
            // 
            // chkTFXPsw
            // 
            this.chkTFXPsw.AutoSize = true;
            this.chkTFXPsw.Location = new System.Drawing.Point(178, 31);
            this.chkTFXPsw.Name = "chkTFXPsw";
            this.chkTFXPsw.Size = new System.Drawing.Size(72, 16);
            this.chkTFXPsw.TabIndex = 24;
            this.chkTFXPsw.Text = "期貨密碼";
            this.chkTFXPsw.UseVisualStyleBackColor = true;
            // 
            // cboCond
            // 
            this.cboCond.FormattingEnabled = true;
            this.cboCond.Location = new System.Drawing.Point(346, 15);
            this.cboCond.Name = "cboCond";
            this.cboCond.Size = new System.Drawing.Size(62, 20);
            this.cboCond.TabIndex = 30;
            // 
            // Form1
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(6F, 12F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(850, 467);
            this.Controls.Add(this.chkTFXPsw);
            this.Controls.Add(this.GroupMIXQuery);
            this.Controls.Add(this.txtMSN);
            this.Controls.Add(this.btnClearMSN);
            this.Controls.Add(this.label20);
            this.Controls.Add(this.txtResult);
            this.Controls.Add(this.btnClearResult);
            this.Controls.Add(this.label19);
            this.Controls.Add(this.txtConnStatus);
            this.Controls.Add(this.groupBox1);
            this.Controls.Add(this.TFXGB);
            this.Controls.Add(this.StockGB);
            this.Controls.Add(this.label3);
            this.Controls.Add(this.cbACCOUNT);
            this.Controls.Add(this.btnLogout);
            this.Controls.Add(this.btnDisconnect);
            this.Controls.Add(this.btnConnect);
            this.Controls.Add(this.btnLogin);
            this.Controls.Add(this.txtPwd);
            this.Controls.Add(this.label2);
            this.Controls.Add(this.txtUID);
            this.Controls.Add(this.label1);
            this.Name = "Form1";
            this.Text = "TradeObj Test";
            this.FormClosing += new System.Windows.Forms.FormClosingEventHandler(this.Form1_FormClosing);
            this.FormClosed += new System.Windows.Forms.FormClosedEventHandler(this.Form1_FormClosed);
            this.Load += new System.EventHandler(this.Form1_Load);
            this.StockGB.ResumeLayout(false);
            this.StockGB.PerformLayout();
            this.TFXGB.ResumeLayout(false);
            this.TFXGB.PerformLayout();
            this.groupBox1.ResumeLayout(false);
            this.groupBox1.PerformLayout();
            this.GroupMIXQuery.ResumeLayout(false);
            this.GroupMIXQuery.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label label1;
        private System.Windows.Forms.TextBox txtUID;
        private System.Windows.Forms.TextBox txtPwd;
        private System.Windows.Forms.Label label2;
        private System.Windows.Forms.Button btnLogin;
        private System.Windows.Forms.Button btnStkNewOrder;
        private System.Windows.Forms.Button btnStkQryOrder;
        private System.Windows.Forms.Button btnConnect;
        private System.Windows.Forms.Button btnDisconnect;
        private System.Windows.Forms.Button btnLogout;
        private System.Windows.Forms.ComboBox cbACCOUNT;
        private System.Windows.Forms.Label label3;
        private System.Windows.Forms.GroupBox StockGB;
        private System.Windows.Forms.Button btnStkQryPosition;
        private System.Windows.Forms.Button btnStkQryMatch;
        private System.Windows.Forms.Button btnStkModifyOrder;
        private System.Windows.Forms.TextBox txtQMatch;
        private System.Windows.Forms.Label label9;
        private System.Windows.Forms.TextBox txtQCurrent;
        private System.Windows.Forms.Label label8;
        private System.Windows.Forms.TextBox txtOrderNo;
        private System.Windows.Forms.Label label7;
        private System.Windows.Forms.TextBox txtOID;
        private System.Windows.Forms.Label label6;
        private System.Windows.Forms.TextBox txtQty;
        private System.Windows.Forms.Label label5;
        private System.Windows.Forms.TextBox txtStockID;
        private System.Windows.Forms.Label label4;
        private System.Windows.Forms.TextBox txtPrice;
        private System.Windows.Forms.Label label10;
        private System.Windows.Forms.GroupBox TFXGB;
        private System.Windows.Forms.TextBox txtTFXPrice;
        private System.Windows.Forms.Label label11;
        private System.Windows.Forms.TextBox txtTFXQMatch;
        private System.Windows.Forms.Label label12;
        private System.Windows.Forms.TextBox txtTFXQCurrent;
        private System.Windows.Forms.Label label13;
        private System.Windows.Forms.TextBox txtTFXOrderNo;
        private System.Windows.Forms.Label label14;
        private System.Windows.Forms.TextBox txtTFXOID;
        private System.Windows.Forms.Label label15;
        private System.Windows.Forms.TextBox txtTFXQty;
        private System.Windows.Forms.Label label16;
        private System.Windows.Forms.TextBox txtTFXTradeID;
        private System.Windows.Forms.Label label17;
        private System.Windows.Forms.Button btnTFXQryOI;
        private System.Windows.Forms.Button btnTFXQryMatch;
        private System.Windows.Forms.Button btnTFXModifyOrder;
        private System.Windows.Forms.Button btnTFXQryOrder;
        private System.Windows.Forms.Button btnTFXNewOrder;
        private System.Windows.Forms.ComboBox STKAccount;
        private System.Windows.Forms.ComboBox TFXAccount;
        private System.Windows.Forms.GroupBox groupBox1;
        private System.Windows.Forms.ComboBox HKAccount;
        private System.Windows.Forms.TextBox txtHKPrice;
        private System.Windows.Forms.Label label18;
        private System.Windows.Forms.TextBox txtHKAfterQty;
        private System.Windows.Forms.Label labHKAQty;
        private System.Windows.Forms.TextBox txtHKOID;
        private System.Windows.Forms.Label label22;
        private System.Windows.Forms.TextBox txtHKQty;
        private System.Windows.Forms.Label label23;
        private System.Windows.Forms.TextBox txtHKStockID;
        private System.Windows.Forms.Label label24;
        private System.Windows.Forms.Button btnHKQryPosition;
        private System.Windows.Forms.Button btnHKQryMatch;
        private System.Windows.Forms.Button btnHKModifyOrder;
        private System.Windows.Forms.Button btnHKQryOrder;
        private System.Windows.Forms.Button btnHKNewOrder;
        private System.Windows.Forms.CheckBox checkForceQuery;
        private System.Windows.Forms.CheckBox STKCheckForceQuery;
        private System.Windows.Forms.CheckBox TFXCheckForceQuery;
        private System.Windows.Forms.TextBox txtConnStatus;
        private System.Windows.Forms.Label label19;
        private System.Windows.Forms.Button btnClearResult;
        private System.Windows.Forms.TextBox txtResult;
        private System.Windows.Forms.Button btnClearMSN;
        private System.Windows.Forms.Label label20;
        private System.Windows.Forms.TextBox txtMSN;
        private System.Windows.Forms.GroupBox GroupMIXQuery;
        private System.Windows.Forms.ComboBox ALLAccount;
        private System.Windows.Forms.Button btnMixQuery;
        private System.Windows.Forms.TextBox txtParam;
        private System.Windows.Forms.Label label21;
        private System.Windows.Forms.TextBox txtAPI;
        private System.Windows.Forms.Label label25;
        private System.Windows.Forms.ComboBox cbTFXType;
        private System.Windows.Forms.Button btnStkCancelOrder;
        private System.Windows.Forms.Button btnTFXCancelOrder;
        private System.Windows.Forms.CheckBox STKCheckPreOrder;
        private System.Windows.Forms.CheckBox TFXCheckPreOrder;
        private System.Windows.Forms.CheckBox chkTFXPsw;
        private System.Windows.Forms.ComboBox cboCond;
    }
}

