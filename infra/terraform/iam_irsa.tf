module "external_secrets_irsa" {
  source  = "terraform-aws-modules/iam/aws//modules/iam-role-for-service-accounts-eks"
  version = "5.34.0"

  role_name                              = "${var.environment}-${var.cluster_name}-external-secrets-irsa"
  attach_external_secrets_policy         = true
  external_secrets_secrets_manager_arns  = ["*"]

  oidc_providers = {
    main = {
      provider_arn               = module.eks.oidc_provider_arn
      namespace_service_accounts = ["monitoring:external-secrets"]
    }
  }

  tags = local.common_tags
}

module "karpenter_irsa" {
  source  = "terraform-aws-modules/iam/aws//modules/iam-role-for-service-accounts-eks"
  version = "5.34.0"

  role_name                          = "${var.environment}-${var.cluster_name}-karpenter-controller"
  attach_karpenter_controller_policy = true
  karpenter_controller_cluster_name  = module.eks.cluster_name

  oidc_providers = {
    main = {
      provider_arn               = module.eks.oidc_provider_arn
      namespace_service_accounts = ["karpenter:karpenter"]
    }
  }

  tags = local.common_tags
}
