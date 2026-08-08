namespace TickSample
{
    partial class MainForm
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
			this.label1 = new System.Windows.Forms.Label();
			this.txtSymbolID = new System.Windows.Forms.TextBox();
			this.btnUpdate = new System.Windows.Forms.Button();
			this.txtLog = new System.Windows.Forms.TextBox();
			this.btnClearLog = new System.Windows.Forms.Button();
			this.btnRemove = new System.Windows.Forms.Button();
			this.label2 = new System.Windows.Forms.Label();
			this.labBestBid1 = new System.Windows.Forms.Label();
			this.label3 = new System.Windows.Forms.Label();
			this.labBestBid2 = new System.Windows.Forms.Label();
			this.labBestBid3 = new System.Windows.Forms.Label();
			this.labBestBid4 = new System.Windows.Forms.Label();
			this.labBestBid5 = new System.Windows.Forms.Label();
			this.labBestAsk1 = new System.Windows.Forms.Label();
			this.labBestAsk2 = new System.Windows.Forms.Label();
			this.labBestAsk3 = new System.Windows.Forms.Label();
			this.labBestAsk4 = new System.Windows.Forms.Label();
			this.labBestAsk5 = new System.Windows.Forms.Label();
			this.SuspendLayout();
			// 
			// label1
			// 
			this.label1.AutoSize = true;
			this.label1.Location = new System.Drawing.Point(7, 10);
			this.label1.Name = "label1";
			this.label1.Size = new System.Drawing.Size(56, 12);
			this.label1.TabIndex = 0;
			this.label1.Text = "SymbolID:";
			// 
			// txtSymbolID
			// 
			this.txtSymbolID.Location = new System.Drawing.Point(69, 7);
			this.txtSymbolID.Name = "txtSymbolID";
			this.txtSymbolID.Size = new System.Drawing.Size(114, 22);
			this.txtSymbolID.TabIndex = 2;
			// 
			// btnUpdate
			// 
			this.btnUpdate.Location = new System.Drawing.Point(189, 6);
			this.btnUpdate.Name = "btnUpdate";
			this.btnUpdate.Size = new System.Drawing.Size(65, 23);
			this.btnUpdate.TabIndex = 3;
			this.btnUpdate.Text = "Update";
			this.btnUpdate.UseVisualStyleBackColor = true;
			this.btnUpdate.Click += new System.EventHandler(this.btnUpdate_Click);
			// 
			// txtLog
			// 
			this.txtLog.Location = new System.Drawing.Point(4, 99);
			this.txtLog.Multiline = true;
			this.txtLog.Name = "txtLog";
			this.txtLog.ScrollBars = System.Windows.Forms.ScrollBars.Both;
			this.txtLog.Size = new System.Drawing.Size(404, 251);
			this.txtLog.TabIndex = 4;
			// 
			// btnClearLog
			// 
			this.btnClearLog.Location = new System.Drawing.Point(344, 6);
			this.btnClearLog.Name = "btnClearLog";
			this.btnClearLog.Size = new System.Drawing.Size(64, 23);
			this.btnClearLog.TabIndex = 5;
			this.btnClearLog.Text = "ClearLog";
			this.btnClearLog.UseVisualStyleBackColor = true;
			this.btnClearLog.Click += new System.EventHandler(this.btnClearLog_Click);
			// 
			// btnRemove
			// 
			this.btnRemove.Location = new System.Drawing.Point(260, 6);
			this.btnRemove.Name = "btnRemove";
			this.btnRemove.Size = new System.Drawing.Size(65, 23);
			this.btnRemove.TabIndex = 6;
			this.btnRemove.Text = "Remove";
			this.btnRemove.UseVisualStyleBackColor = true;
			this.btnRemove.Click += new System.EventHandler(this.btnRemove_Click);
			// 
			// label2
			// 
			this.label2.AutoSize = true;
			this.label2.Location = new System.Drawing.Point(7, 36);
			this.label2.Name = "label2";
			this.label2.Size = new System.Drawing.Size(32, 12);
			this.label2.TabIndex = 7;
			this.label2.Text = "¶R¶i:";
			// 
			// labBestBid1
			// 
			this.labBestBid1.AutoSize = true;
			this.labBestBid1.Location = new System.Drawing.Point(45, 36);
			this.labBestBid1.Name = "labBestBid1";
			this.labBestBid1.Size = new System.Drawing.Size(0, 12);
			this.labBestBid1.TabIndex = 9;
			// 
			// label3
			// 
			this.label3.AutoSize = true;
			this.label3.Location = new System.Drawing.Point(187, 36);
			this.label3.Name = "label3";
			this.label3.Size = new System.Drawing.Size(32, 12);
			this.label3.TabIndex = 8;
			this.label3.Text = "½æ¥X:";
			// 
			// labBestBid2
			// 
			this.labBestBid2.AutoSize = true;
			this.labBestBid2.Location = new System.Drawing.Point(45, 48);
			this.labBestBid2.Name = "labBestBid2";
			this.labBestBid2.Size = new System.Drawing.Size(0, 12);
			this.labBestBid2.TabIndex = 10;
			// 
			// labBestBid3
			// 
			this.labBestBid3.AutoSize = true;
			this.labBestBid3.Location = new System.Drawing.Point(45, 60);
			this.labBestBid3.Name = "labBestBid3";
			this.labBestBid3.Size = new System.Drawing.Size(0, 12);
			this.labBestBid3.TabIndex = 11;
			// 
			// labBestBid4
			// 
			this.labBestBid4.AutoSize = true;
			this.labBestBid4.Location = new System.Drawing.Point(45, 72);
			this.labBestBid4.Name = "labBestBid4";
			this.labBestBid4.Size = new System.Drawing.Size(0, 12);
			this.labBestBid4.TabIndex = 12;
			// 
			// labBestBid5
			// 
			this.labBestBid5.AutoSize = true;
			this.labBestBid5.Location = new System.Drawing.Point(45, 84);
			this.labBestBid5.Name = "labBestBid5";
			this.labBestBid5.Size = new System.Drawing.Size(0, 12);
			this.labBestBid5.TabIndex = 13;
			// 
			// labBestAsk1
			// 
			this.labBestAsk1.AutoSize = true;
			this.labBestAsk1.Location = new System.Drawing.Point(225, 36);
			this.labBestAsk1.Name = "labBestAsk1";
			this.labBestAsk1.Size = new System.Drawing.Size(0, 12);
			this.labBestAsk1.TabIndex = 14;
			// 
			// labBestAsk2
			// 
			this.labBestAsk2.AutoSize = true;
			this.labBestAsk2.Location = new System.Drawing.Point(225, 48);
			this.labBestAsk2.Name = "labBestAsk2";
			this.labBestAsk2.Size = new System.Drawing.Size(0, 12);
			this.labBestAsk2.TabIndex = 15;
			// 
			// labBestAsk3
			// 
			this.labBestAsk3.AutoSize = true;
			this.labBestAsk3.Location = new System.Drawing.Point(225, 60);
			this.labBestAsk3.Name = "labBestAsk3";
			this.labBestAsk3.Size = new System.Drawing.Size(0, 12);
			this.labBestAsk3.TabIndex = 16;
			// 
			// labBestAsk4
			// 
			this.labBestAsk4.AutoSize = true;
			this.labBestAsk4.Location = new System.Drawing.Point(225, 72);
			this.labBestAsk4.Name = "labBestAsk4";
			this.labBestAsk4.Size = new System.Drawing.Size(0, 12);
			this.labBestAsk4.TabIndex = 17;
			// 
			// labBestAsk5
			// 
			this.labBestAsk5.AutoSize = true;
			this.labBestAsk5.Location = new System.Drawing.Point(225, 84);
			this.labBestAsk5.Name = "labBestAsk5";
			this.labBestAsk5.Size = new System.Drawing.Size(0, 12);
			this.labBestAsk5.TabIndex = 18;
			// 
			// MainForm
			// 
			this.AutoScaleDimensions = new System.Drawing.SizeF(6F, 12F);
			this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
			this.ClientSize = new System.Drawing.Size(412, 357);
			this.Controls.Add(this.labBestAsk5);
			this.Controls.Add(this.labBestAsk4);
			this.Controls.Add(this.labBestAsk3);
			this.Controls.Add(this.labBestAsk2);
			this.Controls.Add(this.labBestAsk1);
			this.Controls.Add(this.labBestBid5);
			this.Controls.Add(this.labBestBid4);
			this.Controls.Add(this.labBestBid3);
			this.Controls.Add(this.labBestBid2);
			this.Controls.Add(this.label3);
			this.Controls.Add(this.labBestBid1);
			this.Controls.Add(this.label2);
			this.Controls.Add(this.btnRemove);
			this.Controls.Add(this.btnClearLog);
			this.Controls.Add(this.txtLog);
			this.Controls.Add(this.btnUpdate);
			this.Controls.Add(this.txtSymbolID);
			this.Controls.Add(this.label1);
			this.Name = "MainForm";
			this.Padding = new System.Windows.Forms.Padding(4, 36, 4, 4);
			this.Text = "JD TickData Sample";
			this.Load += new System.EventHandler(this.MainForm_Load);
			this.FormClosed += new System.Windows.Forms.FormClosedEventHandler(this.MainForm_FormClosed);
			this.ResumeLayout(false);
			this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label label1;
        private System.Windows.Forms.TextBox txtSymbolID;
        private System.Windows.Forms.Button btnUpdate;
        private System.Windows.Forms.TextBox txtLog;
        private System.Windows.Forms.Button btnClearLog;
        private System.Windows.Forms.Button btnRemove;
		private System.Windows.Forms.Label label2;
		private System.Windows.Forms.Label labBestBid1;
		private System.Windows.Forms.Label label3;
		private System.Windows.Forms.Label labBestBid2;
		private System.Windows.Forms.Label labBestBid3;
		private System.Windows.Forms.Label labBestBid4;
		private System.Windows.Forms.Label labBestBid5;
		private System.Windows.Forms.Label labBestAsk1;
		private System.Windows.Forms.Label labBestAsk2;
		private System.Windows.Forms.Label labBestAsk3;
		private System.Windows.Forms.Label labBestAsk4;
		private System.Windows.Forms.Label labBestAsk5;
    }
}

