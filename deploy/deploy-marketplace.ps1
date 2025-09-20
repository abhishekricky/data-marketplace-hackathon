# Secure Data Marketplace - Azure Deployment Script
# This script deploys the complete infrastructure for the BFSI Data Marketplace

param(
    [Parameter(Mandatory=$true)]
    [string]$SubscriptionId,
    
    [Parameter(Mandatory=$true)]
    [string]$ResourceGroupName,
    
    [Parameter(Mandatory=$false)]
    [string]$Location = "East US",
    
    [Parameter(Mandatory=$false)]
    [string]$ProjectName = "securemarketplace",
    
    [Parameter(Mandatory=$false)]
    [string]$Environment = "demo"
)

# Set error action preference
$ErrorActionPreference = "Stop"

Write-Host "🚀 Starting Secure Data Marketplace Deployment" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green

# Connect to Azure
Write-Host "🔐 Connecting to Azure..." -ForegroundColor Yellow
try {
    $context = Get-AzContext
    if ($null -eq $context -or $context.Subscription.Id -ne $SubscriptionId) {
        Connect-AzAccount -SubscriptionId $SubscriptionId
    }
    Write-Host "✅ Successfully connected to Azure subscription: $SubscriptionId" -ForegroundColor Green
}
catch {
    Write-Error "❌ Failed to connect to Azure: $_"
    exit 1
}

# Create Resource Group
Write-Host "📁 Creating/Verifying Resource Group..." -ForegroundColor Yellow
try {
    $rg = Get-AzResourceGroup -Name $ResourceGroupName -ErrorAction SilentlyContinue
    if ($null -eq $rg) {
        New-AzResourceGroup -Name $ResourceGroupName -Location $Location
        Write-Host "✅ Created new resource group: $ResourceGroupName" -ForegroundColor Green
    } else {
        Write-Host "✅ Using existing resource group: $ResourceGroupName" -ForegroundColor Green
    }
}
catch {
    Write-Error "❌ Failed to create/access resource group: $_"
    exit 1
}

# Deploy ARM Template
Write-Host "🏗️ Deploying infrastructure..." -ForegroundColor Yellow
try {
    $templatePath = Join-Path $PSScriptRoot "..\infrastructure\main.json"
    
    $deploymentParams = @{
        ResourceGroupName = $ResourceGroupName
        TemplateFile = $templatePath
        projectName = $ProjectName
        location = $Location
        environment = $Environment
        Name = "SecureMarketplace-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    }
    
    $deployment = New-AzResourceGroupDeployment @deploymentParams
    
    if ($deployment.ProvisioningState -eq "Succeeded") {
        Write-Host "✅ Infrastructure deployment completed successfully!" -ForegroundColor Green
        
        # Extract outputs
        $outputs = $deployment.Outputs
        $storageAccount = $outputs.storageAccountName.Value
        $dataFactory = $outputs.dataFactoryName.Value
        $synapse = $outputs.synapseWorkspaceName.Value
        $keyVault = $outputs.keyVaultName.Value
        $apiManagement = $outputs.apiManagementName.Value
        $mlWorkspace = $outputs.mlWorkspaceName.Value
        
        Write-Host "📋 Deployment Summary:" -ForegroundColor Cyan
        Write-Host "   Storage Account: $storageAccount" -ForegroundColor White
        Write-Host "   Data Factory: $dataFactory" -ForegroundColor White
        Write-Host "   Synapse Workspace: $synapse" -ForegroundColor White
        Write-Host "   Key Vault: $keyVault" -ForegroundColor White
        Write-Host "   API Management: $apiManagement" -ForegroundColor White
        Write-Host "   ML Workspace: $mlWorkspace" -ForegroundColor White
    } else {
        Write-Error "❌ Infrastructure deployment failed with state: $($deployment.ProvisioningState)"
        exit 1
    }
}
catch {
    Write-Error "❌ Failed to deploy infrastructure: $_"
    exit 1
}

# Configure Data Lake Storage
Write-Host "💾 Configuring Data Lake Storage..." -ForegroundColor Yellow
try {
    $ctx = (Get-AzStorageAccount -ResourceGroupName $ResourceGroupName -Name $storageAccount).Context
    
    # Create containers for different data categories
    $containers = @("raw-data", "processed-data", "curated-data", "secure-data", "sandbox", "synapse")
    
    foreach ($container in $containers) {
        $existing = Get-AzStorageContainer -Name $container -Context $ctx -ErrorAction SilentlyContinue
        if ($null -eq $existing) {
            New-AzStorageContainer -Name $container -Context $ctx -Permission Off
            Write-Host "   ✅ Created container: $container" -ForegroundColor Green
        }
    }
}
catch {
    Write-Warning "⚠️ Some storage configuration may have failed: $_"
}

# Set up Key Vault permissions
Write-Host "🔐 Configuring Key Vault permissions..." -ForegroundColor Yellow
try {
    $currentUser = (Get-AzContext).Account.Id
    Set-AzKeyVaultAccessPolicy -VaultName $keyVault -UserPrincipalName $currentUser -PermissionsToSecrets Get,Set,List,Delete
    Write-Host "✅ Key Vault permissions configured" -ForegroundColor Green
}
catch {
    Write-Warning "⚠️ Key Vault permission configuration may have failed: $_"
}

# Create sample data and configurations
Write-Host "📊 Setting up sample data and configurations..." -ForegroundColor Yellow

# Create configuration file
$config = @{
    subscription = $SubscriptionId
    resourceGroup = $ResourceGroupName
    location = $Location
    environment = $Environment
    services = @{
        storageAccount = $storageAccount
        dataFactory = $dataFactory
        synapseWorkspace = $synapse
        keyVault = $keyVault
        apiManagement = $apiManagement
        mlWorkspace = $mlWorkspace
    }
    endpoints = @{
        storageEndpoint = "https://$storageAccount.dfs.core.windows.net"
        synapseEndpoint = "https://$synapse.dev.azuresynapse.net"
        apiEndpoint = "https://$apiManagement.azure-api.net"
    }
    demoData = @{
        bankingDataset = "sample-banking-transactions"
        insuranceDataset = "sample-insurance-claims"
        fintechDataset = "sample-fintech-metrics"
    }
} | ConvertTo-Json -Depth 10

$configPath = Join-Path $PSScriptRoot "..\config\deployment-config.json"
$configDir = Split-Path $configPath -Parent
if (!(Test-Path $configDir)) {
    New-Item -ItemType Directory -Path $configDir -Force
}
$config | Out-File -FilePath $configPath -Encoding UTF8

Write-Host "✅ Configuration saved to: $configPath" -ForegroundColor Green

# Final summary
Write-Host ""
Write-Host "🎉 Secure Data Marketplace Deployment Complete!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next Steps:" -ForegroundColor Cyan
Write-Host "1. Review the configuration file: $configPath" -ForegroundColor White
Write-Host "2. Upload sample datasets using the data upload script" -ForegroundColor White
Write-Host "3. Configure API Management policies and security" -ForegroundColor White
Write-Host "4. Set up the web portal and demo scenarios" -ForegroundColor White
Write-Host ""
Write-Host "🌐 Access Points:" -ForegroundColor Cyan
Write-Host "   Azure Portal: https://portal.azure.com" -ForegroundColor White
Write-Host "   Synapse Studio: https://$synapse.dev.azuresynapse.net" -ForegroundColor White
Write-Host "   API Management: https://$apiManagement.azure-api.net" -ForegroundColor White
Write-Host "   ML Studio: https://ml.azure.com" -ForegroundColor White
Write-Host ""
Write-Host "💡 For troubleshooting, check the deployment logs in Azure Portal" -ForegroundColor Yellow

# Log deployment details
$logEntry = @{
    timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    subscription = $SubscriptionId
    resourceGroup = $ResourceGroupName
    location = $Location
    environment = $Environment
    status = "Success"
    services = @($storageAccount, $dataFactory, $synapse, $keyVault, $apiManagement, $mlWorkspace)
} | ConvertTo-Json

$logPath = Join-Path $PSScriptRoot "..\logs\deployment-$(Get-Date -Format 'yyyyMMdd-HHmmss').json"
$logDir = Split-Path $logPath -Parent
if (!(Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir -Force
}
$logEntry | Out-File -FilePath $logPath -Encoding UTF8

Write-Host "📝 Deployment logged to: $logPath" -ForegroundColor Gray