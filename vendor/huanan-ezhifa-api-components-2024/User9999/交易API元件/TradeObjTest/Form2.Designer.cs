namespace TradeObjTest
{
    partial class Form2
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
            this.ALLAccount = new System.Windows.Forms.ComboBox();
            this.txtMIXQueryData = new System.Windows.Forms.TextBox();
            this.label1 = new System.Windows.Forms.Label();
            this.txtAPI = new System.Windows.Forms.TextBox();
            this.txtParam = new System.Windows.Forms.TextBox();
            this.label2 = new System.Windows.Forms.Label();
            this.QueryButton = new System.Windows.Forms.Button();
            this.btnClose = new System.Windows.Forms.Button();
            this.SuspendLayout();
            // 
            // ALLAccount
            // 
            this.ALLAccount.FormattingEnabled = true;
            this.ALLAccount.Location = new System.Drawing.Point(12, 11);
            this.ALLAccount.Margin = new System.Windows.Forms.Padding(3, 2, 3, 2);
            this.ALLAccount.Name = "ALLAccount";
            this.ALLAccount.Size = new System.Drawing.Size(300, 23);
            this.ALLAccount.TabIndex = 15;
            // 
            // txtMIXQueryData
            // 
            this.txtMIXQueryData.Location = new System.Drawing.Point(15, 72);
            this.txtMIXQueryData.Multiline = true;
            this.txtMIXQueryData.Name = "txtMIXQueryData";
            this.txtMIXQueryData.Size = new System.Drawing.Size(678, 179);
            this.txtMIXQueryData.TabIndex = 16;
            // 
            // label1
            // 
            this.label1.AutoSize = true;
            this.label1.Location = new System.Drawing.Point(11, 44);
            this.label1.Name = "label1";
            this.label1.Size = new System.Drawing.Size(94, 15);
            this.label1.TabIndex = 17;
            this.label1.Text = "MIXQDataAPI";
            // 
            // txtAPI
            // 
            this.txtAPI.Location = new System.Drawing.Point(105, 39);
            this.txtAPI.Name = "txtAPI";
            this.txtAPI.Size = new System.Drawing.Size(85, 25);
            this.txtAPI.TabIndex = 18;
            // 
            // txtParam
            // 
            this.txtParam.Location = new System.Drawing.Point(310, 39);
            this.txtParam.Name = "txtParam";
            this.txtParam.Size = new System.Drawing.Size(323, 25);
            this.txtParam.TabIndex = 20;
            // 
            // label2
            // 
            this.label2.AutoSize = true;
            this.label2.Location = new System.Drawing.Point(205, 44);
            this.label2.Name = "label2";
            this.label2.Size = new System.Drawing.Size(107, 15);
            this.label2.TabIndex = 19;
            this.label2.Text = "MIXQDataParam";
            // 
            // QueryButton
            // 
            this.QueryButton.Location = new System.Drawing.Point(639, 36);
            this.QueryButton.Name = "QueryButton";
            this.QueryButton.Size = new System.Drawing.Size(54, 30);
            this.QueryButton.TabIndex = 21;
            this.QueryButton.Text = "查詢";
            this.QueryButton.UseVisualStyleBackColor = true;
            this.QueryButton.Click += new System.EventHandler(this.QueryButton_Click);
            // 
            // btnClose
            // 
            this.btnClose.Location = new System.Drawing.Point(639, 257);
            this.btnClose.Name = "btnClose";
            this.btnClose.Size = new System.Drawing.Size(54, 31);
            this.btnClose.TabIndex = 22;
            this.btnClose.Text = "關閉";
            this.btnClose.UseVisualStyleBackColor = true;
            this.btnClose.Click += new System.EventHandler(this.btnClose_Click);
            // 
            // Form2
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(8F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(700, 296);
            this.ControlBox = false;
            this.Controls.Add(this.btnClose);
            this.Controls.Add(this.QueryButton);
            this.Controls.Add(this.txtParam);
            this.Controls.Add(this.label2);
            this.Controls.Add(this.txtAPI);
            this.Controls.Add(this.label1);
            this.Controls.Add(this.txtMIXQueryData);
            this.Controls.Add(this.ALLAccount);
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "Form2";
            this.Text = "Query Data";
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.ComboBox ALLAccount;
        private System.Windows.Forms.TextBox txtMIXQueryData;
        private System.Windows.Forms.Label label1;
        private System.Windows.Forms.TextBox txtAPI;
        private System.Windows.Forms.TextBox txtParam;
        private System.Windows.Forms.Label label2;
        private System.Windows.Forms.Button QueryButton;
        private System.Windows.Forms.Button btnClose;
    }
}