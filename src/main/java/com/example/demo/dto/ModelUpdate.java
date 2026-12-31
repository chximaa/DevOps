package com.example.demo.dto;

import jakarta.validation.constraints.*;
import org.hibernate.validator.constraints.URL;

public record ModelUpdate(
        @Size(min = 3, max = 50) @Pattern(regexp = "(?s).*\\S.*") String name,
        @Size(min = 6, max = 1000) String description,
        @Pattern(regexp = "pytorch|tensorflow|sklearn|xgboost|other") String framework,
        @Size(max = 50) @Pattern(regexp = "(?s).*\\S.*") String version,
        @URL @Size(min = 6, max = 200) String artifactUrl) {}
