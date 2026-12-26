variable "subscription_id" {
  type        = string
  description = "Azure subscription ID"
}
variable "location" {
  type    = string
  default = "centralindia"
}
variable "prefix" {
  type    = string
  default = "prernaaks"
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,12}$", var.prefix))
    error_message = "prefix must start with a letter and be 3 to 13 lowercase letters/digits."
  }
}
variable "node_vm_size" {
  type    = string
  default = "Standard_D2s_v5"
}
