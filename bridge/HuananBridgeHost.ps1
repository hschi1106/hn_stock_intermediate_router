[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$InteropPath
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = New-Object Text.UTF8Encoding($false)
Add-Type -AssemblyName System.Windows.Forms
Add-Type -Path $InteropPath
Add-Type -ReferencedAssemblies $InteropPath -TypeDefinition @'
using System;
using System.Collections.Generic;
using DJTRADEOBJLibHNS;

public sealed class HuananEventItem
{
    public int EventID;
    public string ResponseData;
}

public sealed class HuananEventCollector : IDisposable
{
    public readonly TradeAppClass App;
    private readonly Queue<HuananEventItem> events = new Queue<HuananEventItem>();
    private readonly object eventLock = new object();

    public HuananEventCollector()
    {
        App = new TradeAppClass();
        App.OnDataResponse += OnDataResponse;
    }

    private void OnDataResponse(int eventID, string responseData)
    {
        lock (eventLock)
        {
            events.Enqueue(new HuananEventItem { EventID = eventID, ResponseData = responseData ?? String.Empty });
        }
    }

    public HuananEventItem[] Drain()
    {
        lock (eventLock)
        {
            HuananEventItem[] result = events.ToArray();
            events.Clear();
            return result;
        }
    }

    public void Dispose()
    {
        try { App.OnDataResponse -= OnDataResponse; } catch { }
    }
}
'@

$outputLock = New-Object object
$running = $true

function ConvertTo-BridgeBase64([string]$Value) {
    if ($null -eq $Value) { $Value = '' }
    return [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Value))
}

function ConvertFrom-BridgeBase64([string]$Value) {
    return [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($Value))
}

function Write-BridgeLine([string]$Value) {
    [Threading.Monitor]::Enter($outputLock)
    try {
        [Console]::Out.WriteLine($Value)
        [Console]::Out.Flush()
    } finally {
        [Threading.Monitor]::Exit($outputLock)
    }
}

function Write-BridgeResult([string]$RequestId, [object[]]$Values) {
    $encoded = @($Values | ForEach-Object { ConvertTo-BridgeBase64 ([string]$_) })
    Write-BridgeLine ((@('RESULT', $RequestId) + $encoded) -join "`t")
}

function Send-BridgeEvents {
    foreach ($eventItem in $collector.Drain()) {
        Write-BridgeLine ("EVENT`t$($eventItem.EventID)`t$(ConvertTo-BridgeBase64 $eventItem.ResponseData)")
    }
}

$collector = New-Object HuananEventCollector
$app = $collector.App

$startupEnabled = $env:HN_BRIDGE_STARTUP -eq '1'
$startupTradeDas = $env:HN_BRIDGE_TRADE_DAS
$startupUid = $env:HN_BRIDGE_UID
$startupPassword = $env:HN_BRIDGE_PASSWORD
$startupPasswordType = $env:HN_BRIDGE_PASSWORD_TYPE
Remove-Item Env:HN_BRIDGE_STARTUP, Env:HN_BRIDGE_TRADE_DAS, Env:HN_BRIDGE_UID, Env:HN_BRIDGE_PASSWORD, Env:HN_BRIDGE_PASSWORD_TYPE -ErrorAction SilentlyContinue

if ($startupEnabled) {
    [int]$initErrCode = 0; [string]$initErrMsg = ''
    $initRet = $app.Init($startupTradeDas, [ref]$initErrCode, [ref]$initErrMsg)
    [int]$loginErrCode = 0; [string]$loginErrMsg = ''
    $loginRet = $app.Login($startupUid, $startupPassword, $startupPasswordType, [ref]$loginErrCode, [ref]$loginErrMsg)
    Write-BridgeLine ((@(
        'STARTUP',
        (ConvertTo-BridgeBase64 ([string]$initRet)),
        (ConvertTo-BridgeBase64 ([string]$initErrCode)),
        (ConvertTo-BridgeBase64 $initErrMsg),
        (ConvertTo-BridgeBase64 ([string]$loginRet)),
        (ConvertTo-BridgeBase64 ([string]$loginErrCode)),
        (ConvertTo-BridgeBase64 $loginErrMsg)
    )) -join "`t")
} else {
    Write-BridgeLine 'STARTUP'
}

try {
    $readTask = [Console]::In.ReadLineAsync()
    while ($running) {
        while (-not $readTask.IsCompleted -and $running) {
            [Windows.Forms.Application]::DoEvents()
            Send-BridgeEvents
            Start-Sleep -Milliseconds 10
        }
        if (-not $running) { break }
        $line = $readTask.Result
        if ($null -eq $line) { break }
        $parts = $line -split "`t"
        $requestId = if ($parts.Length -gt 1) { $parts[1] } else { '0' }
        try {
            if ($parts.Length -lt 3 -or $parts[0] -ne 'CALL') { throw 'Invalid bridge command.' }
            $method = $parts[2]
            $arguments = @()
            if ($parts.Length -gt 3) {
                $arguments = @($parts[3..($parts.Length - 1)] | ForEach-Object { ConvertFrom-BridgeBase64 $_ })
            }
            $values = switch ($method) {
                'PING' { @('PONG'); break }
                'INIT' {
                    [int]$errCode = 0; [string]$errMsg = ''
                    $ret = $app.Init($arguments[0], [ref]$errCode, [ref]$errMsg)
                    @($ret, $errCode, $errMsg); break
                }
                'LOGIN' {
                    [int]$errCode = 0; [string]$errMsg = ''
                    $ret = $app.Login($arguments[0], $arguments[1], $arguments[2], [ref]$errCode, [ref]$errMsg)
                    @($ret, $errCode, $errMsg); break
                }
                'CONNECT' { @($app.Connect()); break }
                'DISCONNECT' { $app.Disconnect(); @(''); break }
                'LOGOUT' { $app.Logout($arguments[0]); @(''); break }
                'FINI' { $app.Fini(); @(''); break }
                'GET_ACCOUNT_COUNT' { @($app.GetAccountCount()); break }
                'GET_ACCOUNT' { @($app.GetAccount([int]$arguments[0])); break }
                'STOCK_NEW_ORDER' {
                    @($app.Stock_NewOrder($arguments[0], [int]$arguments[1], [int]$arguments[2], [int]$arguments[3],
                        [int]$arguments[4], $arguments[5], [int]$arguments[6], [int]$arguments[7], $arguments[8],
                        $arguments[9], [int]$arguments[10], $arguments[11])); break
                }
                'STOCK_MODIFY_ORDER' {
                    @($app.Stock_ModifyOrder($arguments[0], [int]$arguments[1], [int]$arguments[2], [int]$arguments[3],
                        $arguments[4], $arguments[5], $arguments[6], [int]$arguments[7], [int]$arguments[8],
                        [int]$arguments[9], [int]$arguments[10], [int]$arguments[11], $arguments[12], $arguments[13],
                        [int]$arguments[14], $arguments[15], $arguments[16])); break
                }
                'STOCK_CANCEL_ORDER' {
                    @($app.Stock_CancelOrder($arguments[0], [int]$arguments[1], [int]$arguments[2], [int]$arguments[3],
                        $arguments[4], $arguments[5], $arguments[6], [int]$arguments[7], [int]$arguments[8],
                        [int]$arguments[9], [int]$arguments[10], [int]$arguments[11], $arguments[12], $arguments[13])); break
                }
                'STOCK_QUERY_ORDER' { @($app.Stock_QueryOrder($arguments[0], [int]$arguments[1])); break }
                'STOCK_QUERY_MATCH' { @($app.Stock_QueryMatch($arguments[0], [int]$arguments[1])); break }
                'STOCK_QUERY_POSITION' { @($app.Stock_QueryPosition($arguments[0], [int]$arguments[1], [int]$arguments[2])); break }
                'MIX_QUERY_DATA' { @($app.MIX_QueryData($arguments[0], $arguments[1], $arguments[2])); break }
                'CLOSE' {
                    try { $app.Fini() } catch { }
                    $running = $false
                    @(''); break
                }
                default { throw "Unknown bridge method: $method" }
            }
            Write-BridgeResult $requestId $values
            Send-BridgeEvents
        } catch {
            Write-BridgeLine ("ERROR`t$requestId`t$(ConvertTo-BridgeBase64 $_.Exception.GetType().Name)`t$(ConvertTo-BridgeBase64 $_.Exception.Message)")
        }
        if ($running) { $readTask = [Console]::In.ReadLineAsync() }
    }
} finally {
    try { $collector.Dispose() } catch { }
}
