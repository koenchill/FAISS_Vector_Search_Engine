resource "aws_sqs_queue" "karpenter_interruption" {
  name                      = "${var.environment}-${var.cluster_name}-karpenter-interruption"
  message_retention_seconds = 300
  kms_master_key_id         = aws_kms_key.eks_secrets.arn
  tags                      = local.common_tags
}

resource "helm_release" "karpenter" {
  name             = "karpenter"
  namespace        = "karpenter"
  create_namespace = true
  repository       = "oci://public.ecr.aws/karpenter"
  chart            = "karpenter"
  version          = "0.37.0"

  set {
    name  = "settings.clusterName"
    value = module.eks.cluster_name
  }

  set {
    name  = "serviceAccount.annotations.eks\\.amazonaws\\.com/role-arn"
    value = module.karpenter_irsa.iam_role_arn
  }

  depends_on = [module.eks, module.karpenter_irsa]
}
