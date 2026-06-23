# provision.py — Create the resource group and storage account via Management SDK
import os
import sys
from azure.identity import DefaultAzureCredential
from azure.mgmt.resource import ResourceManagementClient
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.storage.models import StorageAccountCreateParameters, Sku

# Retrieve environment variables set in PowerShell
try:
    SUBSCRIPTION_ID = os.environ["AZURE_SUBSCRIPTION_ID"]
    RG = os.environ["AZURE_RG"]
    LOCATION = os.environ["AZURE_LOCATION"]
    ACCOUNT = os.environ["STORAGE_ACCOUNT_NAME"]
except KeyError as e:
    print(f"Missing environment variable: {e}")
    print("Please ensure you have set your $env: variables in this PowerShell session.")
    sys.exit(1)

# Initialize keyless credentials using your az login token
cred = DefaultAzureCredential()
resource_client = ResourceManagementClient(cred, SUBSCRIPTION_ID)
storage_client = StorageManagementClient(cred, SUBSCRIPTION_ID)

# Create or Update Resource Group (This is idempotent; won't fail if it exists)
print(f"Ensuring Resource Group '{RG}' exists in '{LOCATION}'...")
resource_client.resource_groups.create_or_update(RG, {"location": LOCATION})
print(f"Resource group '{RG}' is ready.")

# Define Storage Account specifications
params = StorageAccountCreateParameters(
    sku=Sku(name="Standard_LRS"),
    kind="StorageV2",
    location=LOCATION,
    enable_https_traffic_only=True,
    minimum_tls_version="TLS1_2",
    allow_blob_public_access=False,   # Secure setup: static sites use $web endpoint, not public blobs
)

print(f"Creating storage account '{ACCOUNT}' (This is a long-running operation)...")
# begin_create returns an asynchronous LRO poller
poller = storage_client.storage_accounts.begin_create(RG, ACCOUNT, params)

# Wait/block thread execution until Azure spins up the infrastructure
account_result = poller.result()   

print("\n--- Provisioning Complete ---")
print("Account Name:       ", account_result.name)
print("Primary Web Endpoint:", account_result.primary_endpoints.web)