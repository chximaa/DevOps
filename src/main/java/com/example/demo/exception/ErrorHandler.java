package com.example.demo.exception;

import java.util.Map;
import org.springframework.context.MessageSource;
import org.springframework.context.i18n.LocaleContextHolder;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.*;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.method.annotation.*;
import org.springframework.web.servlet.resource.NoResourceFoundException;

@RestControllerAdvice
public class ErrorHandler {
    private final MessageSource messages;

    public ErrorHandler(MessageSource messages) { this.messages = messages; }

    private ResponseEntity<Map<String, String>> error(int status, String code) {
        var locale = LocaleContextHolder.getLocale();
        return ResponseEntity.status(status).header("Content-Language", locale.getLanguage())
                .body(Map.of("error", code, "message", messages.getMessage(code, null, locale)));
    }

    @ExceptionHandler({MethodArgumentTypeMismatchException.class, HandlerMethodValidationException.class,
            InvalidQueryException.class})
    ResponseEntity<?> params() { return error(400, "PARAMS_NOT_VALID"); }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ResponseEntity<?> validation(MethodArgumentNotValidException ex) {
        return ex.getParameter().hasParameterAnnotation(RequestBody.class) ? body() : params();
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    ResponseEntity<?> body() { return error(400, "BODY_NOT_VALID"); }

    @ExceptionHandler(NotFoundException.class)
    ResponseEntity<?> notFound() { return error(404, "RESOURCE_NOT_FOUND"); }

    @ExceptionHandler(NoResourceFoundException.class)
    ResponseEntity<?> path() { return error(404, "PATH_NOT_FOUND"); }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    ResponseEntity<?> method() { return error(405, "METHOD_NOT_ALLOWED"); }

    @ExceptionHandler(DuplicateEmailException.class)
    ResponseEntity<?> conflict() { return error(409, "DUPLICATE_EMAIL"); }

    @ExceptionHandler(OwnerInUseException.class)
    ResponseEntity<?> owner() { return error(409, "OWNER_IN_USE"); }

    @ExceptionHandler(HttpMediaTypeNotSupportedException.class)
    ResponseEntity<?> unsupported() { return error(415, "UNSUPPORTED_MEDIA"); }

    @ExceptionHandler(HttpMediaTypeNotAcceptableException.class)
    ResponseEntity<?> unacceptable() { return ResponseEntity.status(406).build(); }
}
