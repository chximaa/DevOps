package com.example.demo.dto;

import jakarta.validation.constraints.*;
import java.util.UUID;
import org.hibernate.validator.constraints.URL;

public record ModelInput(
        @NotBlank @Size(min = 3, max = 50) String name,
        @Size(min = 6, max = 1000) String description,
        @NotNull @Pattern(regexp = "pytorch|tensorflow|sklearn|xgboost|other") String framework,
        @NotBlank @Size(max = 50) String version,
        @URL @Size(min = 6, max = 200) String artifactUrl,
        @NotNull UUID owner) {}
