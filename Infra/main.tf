resource "random_string" "suffix" {
  length  = 5
  lower   = true
  upper   = false
  numeric = true
  special = false
}
locals {
  suffix   = random_string.suffix.result
  base     = "${var.prefix}-${local.suffix}"
  acr_name = "${var.prefix}${local.suffix}acr"
  tags = {
    project = "aks-taskboard-lab"
    owner   = "training"
  }
}
resource "azurerm_resource_group" "lab" {
  name     = "${local.base}-rg"
  location = var.location
  tags     = local.tags
}
resource "azurerm_virtual_network" "main" {
  name                = "${local.base}-vnet"
  address_space       = ["10.42.0.0/16"]
  location            = azurerm_resource_group.lab.location
  resource_group_name = azurerm_resource_group.lab.name
  tags                = local.tags
}
resource "azurerm_subnet" "aks" {
  name                 = "aks-nodes"
  resource_group_name  = azurerm_resource_group.lab.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = ["10.42.1.0/24"]
}
resource "azurerm_container_registry" "acr" {
  name                = local.acr_name
  location            = azurerm_resource_group.lab.location
  resource_group_name = azurerm_resource_group.lab.name
  sku                 = "Basic"
  admin_enabled       = false
  tags                = local.tags
}
resource "azurerm_kubernetes_cluster" "aks" {
  name                              = "${local.base}-aks"
  location                          = azurerm_resource_group.lab.location
  resource_group_name               = azurerm_resource_group.lab.name
  dns_prefix                        = "${var.prefix}-${local.suffix}"
  sku_tier                          = "Free"
  role_based_access_control_enabled = true
  default_node_pool {
    name           = "system"
    node_count     = 2
    vm_size        = var.node_vm_size
    vnet_subnet_id = azurerm_subnet.aks.id
    os_sku         = "Ubuntu"
  }
  identity {
    type = "SystemAssigned"
  }
  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
    network_policy      = "azure"
    pod_cidr            = "10.244.0.0/16"
    service_cidr        = "10.43.0.0/16"
    dns_service_ip      = "10.43.0.10"
    load_balancer_sku   = "standard"
  }
  tags = local.tags
}
resource "azurerm_role_assignment" "aks_acr_pull" {
  scope                            = azurerm_container_registry.acr.id
  role_definition_name             = "AcrPull"
  principal_id                     = azurerm_kubernetes_cluster.aks.kubelet_identity[0].object_id
  skip_service_principal_aad_check = true
}
