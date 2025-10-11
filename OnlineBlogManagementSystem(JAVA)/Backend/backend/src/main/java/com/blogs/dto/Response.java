package com.blogs.dto;
 

import com.fasterxml.jackson.annotation.JsonInclude;

import com.blogs.entity.User;
import lombok.Builder;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

import org.springframework.http.ResponseEntity;

@Data
@Builder
@JsonInclude(JsonInclude.Include.NON_NULL)
public class Response {

    private int status;
    private String message;
    
    private String token;
    private String role;
    private String  expirationTime;

    private int totalPage;
    private long totalElement;
    
    @Builder.Default
    private LocalDateTime timestamp = LocalDateTime.now();

    
    private User user;
    
    private List<UserDto> userList;

    private CategoryDto category;
    private List<CategoryDto> categoryList;
	

   
}