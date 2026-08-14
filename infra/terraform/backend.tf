terraform {
  backend "s3" {
    bucket         = "faiss-search-terraform-state"
    key            = "faiss-search/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "faiss-search-terraform-locks"
    encrypt        = true
  }
}
